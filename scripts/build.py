#!/usr/bin/env python3
"""Build the standalone LAIN themes (mode × intensity × accent) into dist/themes/."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tokens import (  # noqa: E402
    ACCENTS,
    FONT_FILE,
    FONT_ROUTE,
    THEMES,
    TRILIUM_TARGET,
    VERSION,
    WIRED,
    REAL,
    full_tokens,
)

STYLE_ORDER = [
    "00-font.css",
    "10-base.css",
    "15-ck-bridge.css",
    "30-controls.css",
    "20-chrome.css",
    "40-content.css",
    "50-code.css",
    "60-special.css",
    "95-responsive.css",
    "99-print.css",
]

STYLE_ORDER_CRT = [
    "00-font.css",
    "10-base.css",
    "15-ck-bridge.css",
    "30-controls.css",
    "20-chrome.css",
    "40-content.css",
    "50-code.css",
    "60-special.css",
    "80-motifs-balanced.css",
    "90-motifs-crt.css",
    "95-responsive.css",
    "99-print.css",
]

STYLE_ORDER_BALANCED = [
    "00-font.css",
    "10-base.css",
    "15-ck-bridge.css",
    "30-controls.css",
    "20-chrome.css",
    "40-content.css",
    "50-code.css",
    "60-special.css",
    "80-motifs-balanced.css",
    "95-responsive.css",
    "99-print.css",
]


def token_block(mode: str, auto: bool = False, accent: str = "teal") -> str:
    lines = ["    /* LAIN semantic tokens — generated from src/tokens.py */"]
    if auto:
        lines.append("    --theme-style-auto: true;")
    for key, value in full_tokens(mode, accent).items():
        lines.append(f"    --lain-{key}: {value};")
    return "#trilium-app {\n" + "\n".join(lines) + "\n}"


def header(theme: dict) -> str:
    mode_label = {"real": "Real World (light)", "wired": "Wired (dark)", "auto": "Auto (follows OS light/dark)"}[theme["mode"]]
    intensity = "CRT / Glitch" if theme["intensity"] == "crt" else "Balanced"
    accent_label = ACCENTS[theme["accent"]]["title"]
    return f"""/*!
 * LAIN // {theme["title"].split("// ", 1)[1]}
 * --------------------------------------------------------------------------
 * Theme ID     : {theme["id"]}
 * Mode         : {mode_label}
 * Accent       : {accent_label}
 * Intensity    : {intensity}
 * Built for    : Trilium {TRILIUM_TARGET} (modern Next theme engine)
 * Version      : {VERSION}
 *
 * INSTALL (Trilium 0.109.x)
 *   1. Create a Code note, language CSS. Paste this entire file.
 *   2. Add labels:
 *        #appTheme={theme["id"]}
 *        #appThemeBase={theme["base"]}
 *      Do NOT add #appCss.
 *   3. Import the bundled font (Departure Mono) as a file note named
 *      "LAIN Mono" and give it:
 *        #customResourceProvider=fonts/{FONT_FILE}
 *      This CSS loads it from {FONT_ROUTE}. Without it, monospace
 *      text falls back to your system's monospace font.
 *   4. Menu -> Options -> Appearance -> Theme: choose "{theme["title"]}".
 *      Press Ctrl+R (or Ctrl+Shift+R) after editing.
 *
 * This is an unofficial fan theme inspired by Serial Experiments Lain.
 * It contains no official artwork or copied interface assets.
 * Font: Departure Mono (SIL OFL 1.1, Helena Zhang). See THIRD_PARTY_NOTICES.md.
 * --------------------------------------------------------------------------
 */
"""


def read_partial(name: str) -> str:
    return (ROOT / "src" / "styles" / name).read_text(encoding="utf-8").rstrip() + "\n"


def build_theme(theme: dict) -> str:
    order = STYLE_ORDER_CRT if theme["intensity"] == "crt" else STYLE_ORDER_BALANCED
    parts = [header(theme)]
    font_css = read_partial(order[0])
    parts.append(font_css)
    accent = theme.get("accent", "teal")
    for name in order[1:]:
        if name == "10-base.css":
            mode = theme["mode"]
            if mode == "auto":
                parts.append(token_block("real", auto=True, accent=accent))
                dark = token_block("wired", accent=accent)
                parts.append("@media (prefers-color-scheme: dark) {\n" + "\n".join("    " + l if l.strip() else l for l in dark.splitlines()) + "\n}\n")
            else:
                parts.append(token_block(mode, accent=accent))
        parts.append(read_partial(name))
    return "\n".join(parts)


def main() -> int:
    out_dir = ROOT / "dist" / "themes"
    out_dir.mkdir(parents=True, exist_ok=True)
    # remove stale css
    for stale in out_dir.glob("*.css"):
        stale.unlink()
    manifest = {"version": VERSION, "target": f"Trilium {TRILIUM_TARGET}", "font": {"file": FONT_FILE, "route": FONT_ROUTE}, "themes": []}
    for theme in THEMES:
        css = build_theme(theme)
        dest = out_dir / f"{theme['id']}.css"
        dest.write_text(css, encoding="utf-8")
        manifest["themes"].append({**theme, "file": f"themes/{dest.name}", "bytes": len(css.encode("utf-8"))})
        print(f"built {dest.relative_to(ROOT)} ({len(css.encode('utf-8')):,} bytes)")
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Stage bundled font & licenses into dist
    fonts_dir = ROOT / "dist" / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "vendor" / "departure-mono" / "DepartureMono-Regular.woff2", fonts_dir / FONT_FILE)
    shutil.copy2(ROOT / "vendor" / "departure-mono" / "OFL.txt", fonts_dir / "DepartureMono-OFL.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
