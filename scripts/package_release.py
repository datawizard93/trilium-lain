#!/usr/bin/env python3
"""Assemble the end-user release archive from built artifacts and docs."""

from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from tokens import VERSION  # noqa: E402

DOCS = ["README.md", "INSTALL.md", "DESIGN.md", "QA.md", "LICENSE", "THIRD_PARTY_NOTICES.md"]
STAGE_ROOT = ROOT / "dist" / "_package"
RELEASE_NAME = f"lain-trilium-theme-{VERSION}"
RELEASE_ZIP = ROOT / "dist" / "releases" / f"{RELEASE_NAME}.zip"


def copy_tree(src: Path, dst: Path, ignore=None):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore)


def main() -> int:
    manifest = json.loads((ROOT / "dist" / "themes" / "manifest.json").read_text())
    import_bundle = ROOT / "dist" / "releases" / f"{RELEASE_NAME}-trilium-import.zip"
    missing = []
    for doc in DOCS:
        if not (ROOT / doc).exists():
            missing.append(doc)
    for theme in manifest["themes"]:
        if not (ROOT / "dist" / theme["file"]).exists():
            missing.append(theme["file"])
    for p in [
        ROOT / "dist" / "fonts" / "lain-mono.woff2",
        ROOT / "dist" / "fonts" / "DepartureMono-OFL.txt",
        ROOT / "dist" / "icon-pack" / "LAIN-Icons.zip",
        ROOT / "dist" / "icon-pack" / "Tabler-Icons-MIT.txt",
        import_bundle,
        ROOT / "docs" / "screenshots",
    ]:
        if not p.exists():
            missing.append(str(p.relative_to(ROOT)))
    if missing:
        print("ERROR: missing release inputs (run build, icons, screenshots and import bundle first):", file=sys.stderr)
        for m in missing:
            print(" -", m, file=sys.stderr)
        return 1

    if STAGE_ROOT.exists():
        shutil.rmtree(STAGE_ROOT)
    stage = STAGE_ROOT / RELEASE_NAME
    stage.mkdir(parents=True)

    for doc in DOCS:
        shutil.copy2(ROOT / doc, stage / doc)
    copy_tree(ROOT / "docs" / "screenshots", stage / "docs" / "screenshots")
    copy_tree(ROOT / "dist" / "themes", stage / "dist" / "themes")
    copy_tree(ROOT / "dist" / "fonts", stage / "dist" / "fonts")
    copy_tree(ROOT / "dist" / "icon-pack", stage / "dist" / "icon-pack")

    # import bundle only (not older full release archives or the staging dir)
    rel_dir = stage / "dist" / "releases"
    rel_dir.mkdir(parents=True)
    shutil.copy2(import_bundle, rel_dir / import_bundle.name)

    RELEASE_ZIP.parent.mkdir(parents=True, exist_ok=True)
    if RELEASE_ZIP.exists():
        RELEASE_ZIP.unlink()
    count = 0
    with zipfile.ZipFile(RELEASE_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                zf.write(path, arcname=str(Path(RELEASE_NAME) / path.relative_to(stage)))
                count += 1
    shutil.rmtree(STAGE_ROOT)

    print(f"release: {RELEASE_ZIP.relative_to(ROOT)}")
    print(f"files: {count}, bytes: {RELEASE_ZIP.stat().st_size:,}, version: {VERSION}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
