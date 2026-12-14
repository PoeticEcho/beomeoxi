#!/usr/bin/env python3
"""로컬 확인용 정적 서버 — 루트 `vercel.json`의 rewrite까지 흉내 냅니다.

    python3 scripts/local_server.py          # http://127.0.0.1:8899/
    python3 scripts/local_server.py 9000     # 포트 지정

Vercel에서는 `/?article={id}` 요청이 `articles/{id}/index.html`로 rewrite되어
주소는 그대로 둔 채 그 기사 페이지(기사 OG 메타 + `#article=` 이동)를 내려 줍니다.
`python3 -m http.server`는 이 동작을 하지 않아 로컬 검증이 배포와 달라지므로,
이 서버가 같은 규칙(`vercel.json`의 rewrites)을 그대로 적용합니다.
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


def load_rewrites() -> list[dict]:
    """vercel.json의 rewrites 중 query 조건이 붙은 규칙만 읽습니다(이 저장소가 쓰는 형태)."""
    if not CONFIG.exists():
        return []
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    rules = []
    for rule in data.get("rewrites") or []:
        has = [h for h in rule.get("has") or [] if h.get("type") == "query"]
        if len(has) != len(rule.get("has") or []) or not has:
            continue
        rules.append((rule.get("source") or "/", has, rule["destination"]))
    return rules


REWRITES = load_rewrites()

# `vercel.json`은 RE2/JS 문법의 이름 있는 그룹 `(?<id>…)`를 씁니다. 파이썬 `re`는
# `(?P<id>…)`만 알아서, 같은 패턴을 파이썬 문법으로 옮겨 씁니다.
NAMED_GROUP = re.compile(r"\(\?<([A-Za-z_][A-Za-z0-9_]*)>")


def py_pattern(value: str) -> str:
    return NAMED_GROUP.sub(r"(?P<\1>", value)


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
        for source, has, destination in REWRITES:
            if parsed.path != source:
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
                params.update({k: v for k, v in m.groupdict().items() if v is not None})
            if not matched:
                continue

            target = destination
            for key, val in params.items():
                target = target.replace(":" + key, val)
            file_path = ROOT / unquote(target).lstrip("/")
            if file_path.is_dir():
                file_path = file_path / "index.html"
            if not file_path.is_file():
                self.send_error(404, "rewrite destination not found")
                return True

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
    print(f"[local_server] http://127.0.0.1:{port}/  (rewrite {len(REWRITES)}개 적용, root={ROOT})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
