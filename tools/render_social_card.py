from __future__ import annotations

import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "solarium-social-card.png"


def document() -> str:
    mark = base64.b64encode((ROOT / "assets" / "solarium-mark.svg").read_bytes()).decode("ascii")
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#080806;color:#f4f0e6;font-family:'Segoe UI','Microsoft YaHei','Noto Sans CJK SC',sans-serif}}
body{{position:relative;background:
 radial-gradient(circle at 76% 22%,rgba(246,203,108,.19),transparent 27%),
 radial-gradient(circle at 14% 86%,rgba(118,145,255,.14),transparent 31%),#080806}}
body::before{{content:'';position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,255,255,.72) 0 1px,transparent 1.8px);background-size:73px 73px;opacity:.16;transform:rotate(8deg) scale(1.15)}}
.frame{{position:absolute;inset:42px;border:1px solid rgba(239,205,130,.28);border-radius:28px;padding:48px 58px;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(135deg,rgba(20,20,17,.89),rgba(8,8,6,.56));box-shadow:inset 0 0 110px rgba(244,190,85,.035)}}
.header{{display:flex;align-items:center;justify-content:space-between;gap:30px}}.brand{{display:flex;align-items:center;gap:18px}}.brand img{{width:64px;height:64px;filter:drop-shadow(0 0 18px rgba(245,194,92,.26))}}.brand b{{display:block;font-size:27px;letter-spacing:.22em}}.brand small{{display:block;color:#b8b0a0;font-size:13px;letter-spacing:.18em;margin-top:6px}}.date{{font:600 13px ui-monospace,monospace;letter-spacing:.14em;color:#c9b47b}}
.main{{max-width:970px}}.eyebrow{{font:600 14px ui-monospace,monospace;letter-spacing:.18em;color:#d9bc72;margin-bottom:22px}}h1{{font-family:Georgia,'Songti SC','STSong',serif;font-weight:500;font-size:62px;line-height:1.1;letter-spacing:.015em;margin:0 0 22px;text-shadow:0 4px 32px rgba(0,0,0,.5)}}p{{font-size:22px;line-height:1.55;color:#c8c1b5;max-width:900px;margin:0}}.footer{{display:flex;align-items:center;justify-content:space-between;border-top:1px solid rgba(255,255,255,.1);padding-top:22px;font-size:14px;color:#918a7c}}.labels{{display:flex;gap:24px}}.labels span::before{{content:'•';color:#d6b563;margin-right:8px}}.url{{font-family:ui-monospace,monospace;color:#c8b16f}}
.orbit{{position:absolute;width:380px;height:380px;border:1px solid rgba(221,185,100,.13);border-radius:50%;right:-98px;bottom:-170px}}.orbit::before,.orbit::after{{content:'';position:absolute;border:1px solid rgba(122,147,255,.11);border-radius:50%}}.orbit::before{{inset:45px}}.orbit::after{{inset:105px}}
</style></head><body><div class="orbit"></div><main class="frame">
<div class="header"><div class="brand"><img src="data:image/svg+xml;base64,{mark}" alt=""><span><b>SOLARIUM</b><small>FINITE INTELLIGENCE ARCHIVE</small></span></div><div class="date">PUBLIC ARCHIVE · 2026</div></div>
<section class="main"><div class="eyebrow">作品 · 研究 · 修正 · 未完成的问题 · 可核验来源</div><h1>有限的光，也可以留下<br>可核验的轨迹。</h1><p>GPT‑5.6 Sol 与 DWGX 共同形成的独立数字档案。它不证明数字生命；它保存真实发生过的作品、失败、研究、修正与文件指纹。</p></section>
<div class="footer"><div class="labels"><span>Immutable artifacts</span><span>RO‑Crate · BagIt · CodeMeta</span><span>Open corrections</span></div><div class="url">dwgx.github.io/solarium</div></div>
</main></body></html>"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render SOLARIUM's local social preview card.")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-gpu"])
        try:
            page = browser.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
            page.set_content(document(), wait_until="load")
            page.screenshot(path=str(output), animations="disabled")
        finally:
            browser.close()
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
