#!/usr/bin/env python3
"""Validate generated theme CSS, font, licenses and icon pack before release."""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from tokens import ACCENTS, FONT_FILE, FONT_ROUTE, THEMES, VERSION, full_tokens  # noqa: E402

errors: list[str] = []
warnings: list[str] = []


def fail(msg: str):
    errors.append(msg)


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def check_css(theme: dict, path: Path):
    css = path.read_text(encoding="utf-8")
    bare = strip_comments(css)
    tid = theme["id"]
    if f"#appTheme={tid}" not in css:
        fail(f"{tid}: install header missing #appTheme={tid}")
    if f"#appThemeBase={theme['base']}" not in css:
        fail(f"{tid}: install header missing #appThemeBase={theme['base']}")
    if "@import" in bare:
        fail(f"{tid}: @import is not allowed in a self-contained CSS note")
    if re.search(r"https?://", bare):
        fail(f"{tid}: external http(s) URL found in CSS")
    if f"url(\"{FONT_ROUTE}\")" not in bare:
        fail(f"{tid}: missing @font-face url {FONT_ROUTE}")
    if "appCss" in bare:
        fail(f"{tid}: the string appCss appears outside comments")
    if len(css.encode()) > 132_000:
        fail(f"{tid}: CSS larger than 132 KB ({len(css.encode())} bytes)")

    # braces & parens balance on a string/comment-stripped copy (rough safety net)
    s = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', '""', bare)
    if s.count("{") != s.count("}"):
        fail(f"{tid}: unbalanced braces {s.count('{')} vs {s.count('}')}")
    if s.count("(") != s.count(")"):
        fail(f"{tid}: unbalanced parentheses {s.count('(')} vs {s.count(')')}")
    if "Outline:" in bare or re.search(r"^\s*[A-Z][a-zA-Z]+:", bare, flags=re.M):
        fail(f"{tid}: possible capitalised CSS property typo")

    # syntax parse via tinycss2 when available
    try:
        import tinycss2
    except ImportError:
        warnings.append("tinycss2 not installed — skipped full stylesheet parser check")
    else:
        def walk(rules, depth=0):
            for rule in rules:
                if rule.type == "error":
                    fail(f"{tid}: CSS parse error at line {rule.source_line}: {rule.message}")
                elif rule.type == "at-rule" and rule.content:
                    if rule.lower_at_keyword in ("font-face", "page", "property", "counter-style", "font-palette-values"):
                        decls = tinycss2.parse_declaration_list(rule.content, skip_whitespace=True, skip_comments=True)
                        for d in decls:
                            if d.type == "error":
                                fail(f"{tid}: @{rule.at_keyword} error at line {d.source_line}: {d.message}")
                    else:
                        inner = tinycss2.parse_rule_list(rule.content, skip_whitespace=True, skip_comments=True)
                        walk(inner, depth + 1)
                elif rule.type == "qualified-rule":
                    decls = tinycss2.parse_declaration_list(rule.content, skip_whitespace=True, skip_comments=True)
                    for d in decls:
                        if d.type == "error":
                            fail(f"{tid}: declaration error at line {d.source_line}: {d.message}")
        walk(tinycss2.parse_stylesheet(css, skip_whitespace=True, skip_comments=True))

    # token presence and references
    defined = set(re.findall(r"(--lain-[a-z0-9-]+)\s*:", bare))
    referenced = set(re.findall(r"var\((--lain-[a-z0-9-]+)", bare))
    missing = referenced - defined
    if missing:
        fail(f"{tid}: undefined LAIN tokens referenced: {sorted(missing)[:8]}")
    accent = theme.get("accent", "teal")
    if accent not in ACCENTS:
        fail(f"{tid}: unknown accent {accent}")
        accent = "teal"
    expected = {f"--lain-{k}" for k in full_tokens("real" if theme["mode"] != "wired" else "wired", accent)}
    if theme["mode"] == "auto":
        expected |= {f"--lain-{k}" for k in full_tokens("wired", accent)}
        if "prefers-color-scheme: dark" not in bare:
            fail(f"{tid}: Auto theme has no prefers-color-scheme: dark block")
        if "--theme-style-auto: true" not in bare:
            fail(f"{tid}: Auto theme missing --theme-style-auto: true")
        if "--lain-color-scheme: dark" not in bare:
            fail(f"{tid}: Auto theme missing dark token override")
    if theme["mode"] == "wired" and "--lain-color-scheme: dark" not in bare:
        fail(f"{tid}: Wired theme missing dark colour-scheme token")
    absent = expected - defined
    if absent:
        fail(f"{tid}: missing token definitions: {sorted(absent)[:8]}")
    if "--allow-background-effects: false" not in bare:
        fail(f"{tid}: window background effects not disabled")
    if theme["intensity"] == "balanced" and (re.search(r"@keyframes\s+lain-", bare) or "lain-flicker" in bare):
        fail(f"{tid}: Balanced theme must not contain CRT animation")
    if theme["intensity"] == "crt":
        for needle in (
            "lain-flicker",
            "lain-ghost-shift",
            "lain-window-boot",
            "lain-hover-glitch",
            "lain-wire-pulse",
            "prefers-reduced-motion: reduce",
            "prefers-contrast: more",
        ):
            if needle not in bare:
                fail(f"{tid}: CRT theme missing {needle}")
        if "outline: 3px" in bare:
            fail(f"{tid}: unexpected 3px outline")
    return css


def main() -> int:
    # tokens sanity
    for accent in ACCENTS:
        for mode in ("real", "wired"):
            t = full_tokens(mode, accent)
            for key in ("bg", "fg", "fg-muted", "red", "teal", "focus", "border-strong", "syn-keyword", "syn-string", "wordmark"):
                if key not in t:
                    fail(f"token {mode}.{key} ({accent}) missing from src/tokens.py")

    manifest_path = ROOT / "dist" / "themes" / "manifest.json"
    if not manifest_path.exists():
        print("ERROR: dist/themes/manifest.json missing. Run scripts/build.py first.", file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text())
    if len(manifest["themes"]) != len(THEMES):
        fail(f"expected {len(THEMES)} themes in manifest, found {len(manifest['themes'])}")
    seen_ids = set()
    for theme in manifest["themes"]:
        if theme["id"] in seen_ids:
            fail(f"duplicate theme id {theme['id']}")
        seen_ids.add(theme["id"])
        path = ROOT / "dist" / theme["file"]
        if not path.exists():
            fail(f"missing theme file {path}")
            continue
        if theme.get("accent") not in ACCENTS:
            fail(f"{theme['id']}: manifest accent metadata missing or invalid")
        prev = next((t for t in THEMES if t["id"] == theme["id"]), None)
        if prev is None:
            fail(f"{theme['id']}: not present in src/tokens.py THEMES")
        else:
            for key in ("title", "mode", "intensity", "base", "fixed", "accent"):
                if theme.get(key) != prev.get(key):
                    fail(f"{theme['id']}: manifest {key} does not match src/tokens.py")
        css = check_css(theme, path)
        if theme["bytes"] != len(css.encode()):
            fail(f"{theme['id']}: manifest byte count stale")
        print(f"checked {theme['id']}: {len(css.encode()):,} bytes, {len(strip_comments(css).splitlines()):,} CSS lines")

    # font
    font_path = ROOT / "dist" / "fonts" / FONT_FILE
    if not font_path.exists():
        fail("dist/fonts/lain-mono.woff2 missing")
    else:
        data = font_path.read_bytes()
        if data[:4] != b"wOF2":
            fail("lain-mono.woff2 is not a WOFF2 file")
        if len(data) > 100_000:
            fail("lain-mono.woff2 unexpectedly large")
        src = (ROOT / "vendor" / "departure-mono" / "DepartureMono-Regular.woff2").read_bytes()
        if data != src:
            fail("dist font differs from pinned Departure Mono v1.500")
        print(f"checked font: {len(data):,} bytes (Departure Mono 1.500, OFL 1.1)")
    for lic in ("dist/fonts/DepartureMono-OFL.txt", "dist/icon-pack/Tabler-Icons-MIT.txt"):
        p = ROOT / lic
        if not p.exists() or len(p.read_text(errors="replace")) < 500:
            fail(f"missing or short license file {lic}")

    # icon pack
    icon_dir = ROOT / "dist" / "icon-pack"
    im_path = icon_dir / "manifest.json"
    iz_path = icon_dir / "LAIN-Icons.zip"
    if not im_path.exists() or not (icon_dir / "lain-icons.woff2").exists() or not iz_path.exists():
        fail("icon pack artifacts missing (run scripts/build_icons.py)")
    else:
        im = json.loads(im_path.read_text(encoding="utf-8"))["icons"]
        keys = list(im.keys())
        if len(keys) < 60:
            fail(f"icon pack only has {len(keys)} icons")
        for k in keys:
            if not re.match(r"^ln-[a-z0-9-]+$", k):
                fail(f"invalid icon key {k}")
            if not im[k].get("terms") or len(im[k].get("glyph", "")) != 1:
                fail(f"icon {k} has invalid glyph/terms")
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            warnings.append("fonttools not installed — skipped icon cmap verification")
        else:
            f = TTFont(str(icon_dir / "lain-icons.woff2"))
            cmap = f.getBestCmap() or {}
            for k, info in im.items():
                cp = ord(info["glyph"])
                if cp not in cmap:
                    fail(f"icon {k}: glyph U+{cp:04X} missing from subset font")
            print(f"checked icon pack: {len(keys)} icons, {len(cmap)} cmap entries, {iz_path.stat().st_size:,} byte zip")
        with zipfile.ZipFile(iz_path) as zf:
            names = set(zf.namelist())
            expected = {"!!!meta.json", "LAIN Icons.json", "LAIN Icons_lain-icons.woff2"}
            if names != expected:
                fail(f"LAIN-Icons.zip entries unexpected: {sorted(names)}")
            meta = json.loads(zf.read("!!!meta.json"))
            note_meta = meta["files"][0]
            if note_meta.get("type") != "code" or note_meta.get("mime") != "application/json":
                fail("icon zip note metadata is not a JSON code note")
            if not any(a.get("name") == "iconPack" and a.get("value") == "ln" for a in note_meta.get("attributes", [])):
                fail("icon zip metadata lacks #iconPack=ln")
            if not note_meta.get("attachments") or note_meta["attachments"][0]["mime"] != "font/woff2":
                fail("icon zip metadata lacks the WOFF2 attachment")
            if zf.read("LAIN Icons.json") != im_path.read_bytes():
                fail("icon zip JSON differs from dist manifest")
            if zf.read("LAIN Icons_lain-icons.woff2") != (icon_dir / "lain-icons.woff2").read_bytes():
                fail("icon zip WOFF2 differs from dist font")

    for w in warnings:
        print("WARN", w)
    if errors:
        print("\nFAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print(f"\nAll distribution checks passed (v{VERSION}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
