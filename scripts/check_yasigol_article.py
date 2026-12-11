#!/usr/bin/env python3
"""범어자이 새 기사 로컬 검수 — 기사 모달·중간 사진·정적 페이지."""
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = "/workspace/work/beomeoxi"
OUT = "/workspace/downloads"
PORT = 8241
AID = "2026-12-11-yasigol-three-parks"


def pick_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    port_ = pick_port()
    serve = subprocess.Popen([sys.executable, "-m", "http.server", str(port_), "--bind", "127.0.0.1"],
                             cwd=SITE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    report = {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--no-sandbox"])
            for tag, w, h in [("desktop", 1440, 900), ("mobile", 390, 844)]:
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                errs, failed = [], []
                pg.on("console", lambda m, e=errs: e.append(m.text) if m.type == "error" else None)
                pg.on("requestfailed", lambda r, f=failed: f.append(r.url + " " + (r.failure or "")))
                resp = pg.goto(f"http://127.0.0.1:{port_}/?article={AID}", wait_until="networkidle")
                pg.wait_for_timeout(900)
                info = pg.evaluate("""() => {
                  const m = document.querySelector('#article-modal');
                  const imgs = [...document.querySelectorAll('#article-body img, #article-photo-img')];
                  return {
                    open: m && m.classList.contains('is-open'),
                    title: (document.querySelector('#article-title')||{}).textContent,
                    cat: (document.querySelector('#article-cat')||{}).textContent,
                    blocks: document.querySelectorAll('#article-body > *').length,
                    figures: document.querySelectorAll('#article-body figure').length,
                    imgs: imgs.map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight})),
                    bodyScroll: document.querySelector('#article-body').scrollHeight,
                    share: (document.querySelector('#article-share-url')||{}).textContent
                  };
                }""")
                pg.screenshot(path=f"{OUT}/beomeo_xi_{AID}_{tag}.png", full_page=False)
                # 본문 중간 사진이 보이도록 스크롤 후 캡처
                fig = pg.query_selector("#article-body figure")
                if fig:
                    fig.scroll_into_view_if_needed()
                    pg.wait_for_timeout(500)
                    pg.screenshot(path=f"{OUT}/beomeo_xi_{AID}_{tag}_inline.png")
                report[tag] = {"status": resp.status if resp else None, **info,
                               "console_errors": errs, "failed": failed}
                pg.close()
            b.close()
    finally:
        if serve:
            serve.terminate()

    # 정적 기사 페이지(자바스크립트 없이) 확인
    html = Path(SITE, "articles", AID, "index.html").read_text(encoding="utf-8")
    report["static_page"] = {
        "bytes": len(html),
        "og_title": "og:title" in html,
        "body_figures": html.count("<figure>"),
        "body_imgs": html.count("48-yasigol-parking-aerial.jpg"),
        "has_body": 'class="body"' in html,
    }
    sitemap = Path(SITE, "sitemap.xml").read_text(encoding="utf-8")
    report["sitemap_has_article"] = AID in sitemap
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
