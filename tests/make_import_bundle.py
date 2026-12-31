#!/usr/bin/env python3
"""Build dist/releases/lain-trilium-theme-<version>-trilium-import.zip.

Creates a clean parent note in the test Trilium with the font note and all
theme notes (every mode × intensity × accent), exports it through Trilium's
own ZIP export endpoint, then removes the temporary parent. Importing the
resulting ZIP into any Trilium 0.109 vault recreates the parent, the font note
(#customResourceProvider) and all labelled theme notes.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8080"
TOKEN = (ROOT / "tests" / "etapi_token.txt").read_text().strip()
OUT_DIR = ROOT / "dist" / "releases"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RELEASE_VERSION = (ROOT / "src" / "tokens.py").read_text().split('VERSION = "')[1].split('"')[0]


def etapi(method, path, data=None, raw=False, content_type="application/json"):
    headers = {"Authorization": TOKEN}
    if data is not None:
        if raw:
            headers["Content-Type"] = content_type
            if isinstance(data, str):
                data = data.encode()
        else:
            headers["Content-Type"] = "application/json"
            data = json.dumps(data).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
            return json.loads(body) if body and resp.headers.get("Content-Type", "").startswith("application/json") else body
    except urllib.error.HTTPError as exc:
        print("ETAPI error", method, path, exc.code, exc.read().decode(errors="replace")[:400])
        raise


def create(parent, title, ntype, mime, content):
    return etapi("POST", "/etapi/create-note", {"parentNoteId": parent, "title": title, "type": ntype, "mime": mime, "content": content})


def label(note_id, name, value=""):
    etapi("POST", "/etapi/attributes", {"noteId": note_id, "type": "label", "name": name, "value": value})


def main():
    # remove previous temp bundle parent if recorded
    state_file = ROOT / "tests" / "bundle_state.json"
    if state_file.exists():
        old = json.loads(state_file.read_text()).get("parent")
        if old:
            try:
                etapi("DELETE", f"/etapi/notes/{old}")
            except Exception:
                pass

    manifest = json.loads((ROOT / "dist" / "themes" / "manifest.json").read_text())
    theme_count = len(manifest["themes"])
    parent = create("root", "LAIN Theme", "text", "text/html", f"<p>LAIN theme family for Trilium 0.109.x — font note and {theme_count} CSS themes across four accents. See INSTALL.md.</p>")["note"]["noteId"]
    font = create(parent, "LAIN Mono", "file", "application/octet-stream", "")["note"]["noteId"]
    etapi("PUT", f"/etapi/notes/{font}/content", (ROOT / "dist" / "fonts" / "lain-mono.woff2").read_bytes(), raw=True, content_type="application/octet-stream")
    label(font, "customResourceProvider", "fonts/lain-mono.woff2")

    for theme in manifest["themes"]:
        css = (ROOT / "dist" / theme["file"]).read_text()
        nid = create(parent, theme["title"], "code", "text/css", css)["note"]["noteId"]
        label(nid, "appTheme", theme["id"])
        label(nid, "appThemeBase", theme["base"])

    branch = f"root_{parent}"
    zip_name = f"lain-trilium-theme-{RELEASE_VERSION}-trilium-import.zip"
    zip_path = OUT_DIR / zip_name
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(storage_state=str(ROOT / "tests" / "auth.json"))
        r = ctx.request.get(f"{BASE}/api/branches/{branch}/export/subtree/html/exportbundle")
        if r.status != 200:
            raise SystemExit(f"export failed: {r.status} {r.text()[:300]}")
        zip_path.write_bytes(r.body())
        ctx.close()
        browser.close()

    # verify archive
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        meta = json.loads(z.read("!!!meta.json"))

        def flatten(files):
            for f in files:
                if f.get("noImport"):
                    continue
                yield f
                yield from flatten(f.get("children", []))

        notes = list(flatten(meta["files"]))
        titles = sorted(f["title"] for f in notes)
        labels = {f["title"]: {a["name"]: a["value"] for a in f.get("attributes", [])} for f in notes}
        print("bundle notes:", titles)
        assert "LAIN Mono" in titles and len(notes) == theme_count + 2, notes
        assert labels["LAIN Mono"].get("customResourceProvider") == "fonts/lain-mono.woff2"
        assert sum(1 for f in notes if "appTheme" in labels[f["title"]]) == theme_count
        print("entries:", [n for n in names if not n.startswith("assets/") and not n.endswith(".html")])

    # clean up temp parent from test instance
    etapi("DELETE", f"/etapi/notes/{parent}")
    state_file.write_text(json.dumps({"last_bundle": str(zip_path.relative_to(ROOT)), "parent_removed": True}, indent=2))
    print("wrote", zip_path.relative_to(ROOT), zip_path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
