#!/usr/bin/env python3
"""Build the optional LAIN Icons icon pack for Trilium.

Sources
  * icon-pack/icons.json                       curated list + aliases
  * vendor/tabler-icons/icons.json             pinned codepoint metadata
  * vendor/tabler-webfont/dist/fonts/
        tabler-icons-outline.woff2             pinned outline webfont

Outputs (dist/icon-pack/)
  * lain-icons.woff2                           subset, original codepoints
  * manifest.json                              Trilium icon-pack manifest
  * LAIN-Icons.zip                             manifest.json + lain-icons.woff2
  * icons.json                                 copy of the curated selection
  * Tabler-Icons-MIT.txt                       upstream MIT license
"""

from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLER_VERSION = "3.65.0"
FONT_IN = ROOT / "vendor" / "tabler-webfont" / "dist" / "fonts" / "tabler-icons-outline.woff2"
META_IN = ROOT / "vendor" / "tabler-icons" / "icons.json"
SELECTION = ROOT / "icon-pack" / "icons.json"
OUT = ROOT / "dist" / "icon-pack"


def main() -> int:
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    meta = json.loads(META_IN.read_text(encoding="utf-8"))
    prefix = selection["prefix"]
    icons = {}
    codepoints: list[int] = []
    missing: list[str] = []

    for entry in selection["icons"]:
        src = entry["source"]
        info = meta.get(src)
        style = (info or {}).get("styles", {}).get("outline")
        if not info or not style or "unicode" not in style:
            missing.append(src)
            continue
        cp = int(style["unicode"], 16)
        codepoints.append(cp)
        key = f"{prefix}-{src}"
        icons[key] = {
            "glyph": chr(cp),
            "terms": [entry["display"], *entry.get("terms", [])],
        }

    if missing:
        print("ERROR: icons missing from pinned Tabler metadata:", ", ".join(missing), file=sys.stderr)
        return 1
    if len(set(codepoints)) != len(codepoints):
        print("ERROR: overlapping codepoints in selection", file=sys.stderr)
        return 1

    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError as exc:  # pragma: no cover
        print("ERROR: fonttools is required to build the icon pack:", exc, file=sys.stderr)
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    subset_font = OUT / "lain-icons.woff2"
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_legacy = True
    options.notdef_outline = True
    options.recalc_bounds = True
    options.recalc_timestamp = False
    font = subset.load_font(str(FONT_IN), options)
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=codepoints)
    subsetter.subset(font)
    subset.save_font(font, str(subset_font), options)

    # Verify every requested codepoint survived and that the font opens cleanly.
    check = TTFont(str(subset_font))
    cmap = check.getBestCmap() or {}
    lost = [f"U+{cp:04X}" for cp in codepoints if cp not in cmap]
    if lost:
        print("ERROR: subset font lost glyphs:", ", ".join(lost), file=sys.stderr)
        return 1
    glyph_count = len(getattr(check, "getGlyphOrder", lambda: [])())
    check.close()

    manifest = {"icons": icons}
    manifest_path = OUT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    shutil.copy2(SELECTION, OUT / "icons.json")
    shutil.copy2(ROOT / "vendor" / "tabler-icons" / "LICENSE", OUT / "Tabler-Icons-MIT.txt")

    # A Trilium-importable note export (the same structure the app's
    # Export note -> ZIP produces for a code note with a font attachment).
    # Keys in !!!meta.json are remapped on import, so the fixed IDs here only
    # need to be valid 12-character entity IDs.
    note_id = "LainIcons001"
    attachment_id = "LainIconsFnt"
    meta = {
        "formatVersion": 2,
        "appVersion": "0.109.1",
        "files": [
            {
                "isClone": False,
                "noteId": note_id,
                "notePath": [note_id],
                "title": selection["packName"],
                "notePosition": 80,
                "prefix": None,
                "isExpanded": False,
                "type": "code",
                "mime": "application/json",
                "attributes": [
                    {
                        "type": "label",
                        "name": "iconPack",
                        "value": prefix,
                        "isInheritable": False,
                        "position": 10,
                    }
                ],
                "dataFileName": f'{selection["packName"]}.json',
                "attachments": [
                    {
                        "attachmentId": attachment_id,
                        "title": "lain-icons.woff2",
                        "role": "file",
                        "mime": "font/woff2",
                        "position": 10,
                        "dataFileName": f'{selection["packName"]}_lain-icons.woff2',
                    }
                ],
            }
        ],
    }
    meta_path = OUT / "!!!meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")

    zip_path = OUT / "LAIN-Icons.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(meta_path, arcname="!!!meta.json")
        zf.write(manifest_path, arcname=f'{selection["packName"]}.json')
        zf.write(subset_font, arcname=f'{selection["packName"]}_lain-icons.woff2')

    print(f"icons: {len(icons)} selected, {len(cmap)} codepoints in subset, {glyph_count} glyphs")
    print(f"packaged: {subset_font.relative_to(ROOT)} ({subset_font.stat().st_size:,} bytes)")
    print(f"packaged: {manifest_path.relative_to(ROOT)} ({manifest_path.stat().st_size:,} bytes)")
    print(f"archived: {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size:,} bytes)")
    print(f"source: Tabler Icons {TABLER_VERSION} outline (MIT)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
