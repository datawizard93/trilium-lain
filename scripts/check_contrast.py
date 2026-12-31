#!/usr/bin/env python3
"""WCAG contrast audit for the LAIN palette.

Colours are taken from src/tokens.py, the same source the CSS is generated
from. Semi-transparent backgrounds (e.g. hover tints) are composited over
the mode's editor surface; semi-transparent foregrounds are composited over
the effective background. Fails with exit code 1 if any required pair misses
its threshold.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tokens import ACCENTS, CONTRAST_PAIRS, full_tokens  # noqa: E402

HEX = re.compile(r"^#([0-9a-fA-F]{3,8})$")
FUNC = re.compile(r"^rgba?\(([^)]+)\)$")


def parse_color(value: str):
    """Return (r, g, b, a) with channels in 0..1."""
    value = value.strip()
    m = HEX.match(value)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            h += "ff"
        if len(h) != 8:
            raise ValueError(f"Unsupported hex colour: {value}")
        return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4, 6))
    m = FUNC.match(value)
    if m:
        parts = [p.strip() for p in m.group(1).split(",")]
        if len(parts) not in (3, 4):
            raise ValueError(f"Unsupported rgb colour: {value}")
        r, g, b = [float(p) / 255 for p in parts[:3]]
        a = float(parts[3]) if len(parts) == 4 else 1.0
        return (r, g, b, a)
    raise ValueError(f"Unsupported colour syntax: {value}")


def composite(fg, bg):
    """Source-over composite rgba fg on opaque/translucent bg; returns opaque-ish tuple."""
    fr, fg_, fb, fa = fg
    br, bg_, bb, ba = bg
    out_a = fa + ba * (1 - fa)
    if out_a == 0:
        return (0, 0, 0, 0)
    r = (fr * fa + br * ba * (1 - fa)) / out_a
    g = (fg_ * fa + bg_ * ba * (1 - fa)) / out_a
    b = (fb * fa + bb * ba * (1 - fa)) / out_a
    return (r, g, b, out_a)


def flatten(color, base):
    if color[3] >= 1:
        return color[:3]
    comp = composite(color, base)
    if comp[3] < 1:
        comp = composite(comp, base)
    return comp[:3]


def luminance(rgb):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def main() -> int:
    failures = 0
    total = 0
    for accent in ACCENTS:
        for mode in ("real", "wired"):
            t = full_tokens(mode, accent)
            base = (*flatten(parse_color(t["bg"]), (1, 1, 1, 1)), 1.0)
            print(f"\n== {accent.upper()} / {mode.upper()} ==")
            for fg_key, bg_key, minimum, label in CONTRAST_PAIRS:
                total += 1
                fg = parse_color(t[fg_key])
                bg_raw = parse_color(t[bg_key])
                bg = flatten(bg_raw, base)
                fg_eff = flatten(fg, (*bg, 1.0))
                ratio = contrast(fg_eff, bg)
                ok = ratio >= minimum
                if not ok:
                    failures += 1
                mark = "PASS" if ok else "FAIL"
                print(f"{mark}  {ratio:5.2f}:1 (min {minimum:.1f})  {label:<34} {fg_key} on {bg_key}")
    print(f"\n{total - failures}/{total} pairs pass; {failures} failure(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
