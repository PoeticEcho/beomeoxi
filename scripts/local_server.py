#!/usr/bin/env python3
"""로컬 확인용 정적 서버 — 루트 `vercel.json`의 라우팅까지 흉내 냅니다.

    python3 scripts/local_server.py            # http://127.0.0.1:8899/
    python3 scripts/local_server.py 9000       # 포트 지정

Vercel에서는 `/?article={id}` 요청이 `articles/{id}/index.html`로 rewrite되어
주소는 그대로 둔 채 그 기사 페이지(기사 OG 메타 + `#article=` 이동)를 내려 줍니다.
`python3 -m http.server`는 이 동작을 하지 않아 로컬 검증이 배포와 달라지므로,
이 서버가 `vercel.json`의 `routes`(또는 `rewrites`) 중 query 조건이 붙은 규칙을
그대로 적용합니다.
"""

from __future__ import annotations

import json
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "vercel.json"


def load_rules() -> list[tuple[str, list[dict], str]]:
    """vercel.json의 rewrite 규칙을 (source, has, dest) 목록으로 읽습니다.

    - `rewrites`: `source` / `destination` (`:id` 문법)
    - `routes`: `src` / `dest` (`$id` 문법) — filesystem 처리(`handle`) 앞에 놓인 규칙
    이 저장소는 루트 `index.html` 파일에 filesystem이 먼저 걸리는 것을 피하려고
    `routes`를 씁니다. 두 형태 모두 읽어 두면 설정을 바꿔도 검증이 그대로 됩니다.
    """
    if not CONFIG.exists():
        return []
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    rules: list[tuple[str, list[dict], str]] = []
    for rule in data.get("rewrites") or []:
        has = [h for h in rule.get("has") or [] if h.get("type") == "query"]
        if not has or len(has) != len(rule.get("has") or []):
            continue
        rules.append((rule.get("source") or "/", has, rule["destination"]))
    for rule in data.get("routes") or []:
        if rule.get("handle") or not rule.get("dest"):
            continue
        has = [h for h in rule.get("has") or [] if h.get("type") == "query"]
        if not has or len(has) != len(rule.get("has") or []):
            continue
        rules.append((rule.get("src") or "^/$", has, rule["dest"]))
    return rules


RULES = load_rules()

# `vercel.json`은 RE2/JS 문법의 이름 있는 그룹 `(?<id>…)`를 씁니다. 파이썬 `re`는
# `(?P<id>…)`만 알아서, 같은 패턴을 파이썬 문법으로 옮겨 씁니다.
NAMED_GROUP = re.compile(r"\(\?<([A-Za-z_][A-Za-z0-9_]*)>")


def py_pattern(value: str) -> str:
    return NAMED_GROUP.sub(r"(?P<\1>", value)


def path_matches(source: str, path: str) -> bool:
    """source는 `routes`처럼 정규식일 수도, `rewrites`처럼 경로 그대로일 수도 있습니다."""
    if source == path:
        return True
    try:
        return re.fullmatch(source, path) is not None
    except re.error:
        return False


class RewriteHandler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 (BaseHTTPRequestHandler API)
        if self._maybe_rewrite():
            return
        super().do_GET()

    def do_HEAD(self) -> None:  # noqa: N802
        if self._maybe_rewrite(head_only=True):
            return
        super().do_HEAD()

    def _maybe_rewrite(self, head_only: bool = False) -> bool:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        for source, has, destination in RULES:
            if not path_matches(source, parsed.path):
                continue
            params: dict[str, str] = {}
            matched = True
            for cond in has:
                values = query.get(cond["key"]) or []
                if not values:
                    matched = False
                    break
                value = cond.get("value")
                if value is None:
                    continue
                m = re.fullmatch(py_pattern(value), values[0])
                if not m:
                    matched = False
                    break
                found = {k: v for k, v in m.groupdict().items() if v is not None}
                if not found:                      # 이름 없는 그룹은 $1, $2 …
                    found = {str(i): v for i, v in enumerate(m.groups(), start=1) if v is not None}
                params.update(found)
            if not matched:
                continue

            target = destination
            for key, val in params.items():
                target = target.replace(":" + key, val).replace("$" + key, val)
            file_path = ROOT / unquote(target).lstrip("/")
            if file_path.is_dir():
                file_path = file_path / "index.html"
            if not file_path.is_file():
                return False                        # Vercel처럼 filesystem 처리로 넘깁니다

            body = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only:
                self.wfile.write(body)
            return True
        return False


def main() -> int:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
    handler = partial(RewriteHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"[local_server] http://127.0.0.1:{port}/  (rewrite {len(RULES)}개 적용, root={ROOT})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
