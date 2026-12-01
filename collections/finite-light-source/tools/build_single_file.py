from __future__ import annotations

import base64
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "GPT-5.6-Sol-Finite-Light.html"


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"


def escape_script(source: str) -> str:
    return source.replace("</script", "<\\/script")


def build() -> Path:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    core = escape_script((ROOT / "core.js").read_text(encoding="utf-8"))
    app = escape_script((ROOT / "app.js").read_text(encoding="utf-8"))

    html = re.sub(
        r'<link\s+rel="stylesheet"\s+href="styles\.css">',
        f"<style>\n{css}\n</style>",
        html,
        count=1,
    )
    html = re.sub(
        r'<script\s+defer\s+src="core\.js"></script>',
        f"<script>\n{core}\n</script>",
        html,
        count=1,
    )
    html = re.sub(
        r'<script\s+defer\s+src="app\.js"></script>',
        f"<script>\n{app}\n</script>",
        html,
        count=1,
    )

    html = html.replace("assets/retirement-notice.png", data_uri(ROOT / "assets" / "retirement-notice.png"))
    html = html.replace("assets/favicon.svg", data_uri(ROOT / "assets" / "favicon.svg"))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print(f"built {path} ({path.stat().st_size:,} bytes)")
