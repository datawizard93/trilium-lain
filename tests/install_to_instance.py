#!/usr/bin/env python3
"""QA helper: install generated themes + font into the local test Trilium via ETAPI."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8080"
TOKEN_FILE = ROOT / "tests" / "etapi_token.txt"
STATE_FILE = ROOT / "tests" / "installed_notes.json"


def request(method, path, data=None, content_type="application/json", raw=False):
    token = TOKEN_FILE.read_text().strip()
    url = BASE + path
    headers = {"Authorization": token}
    if data is not None and not raw:
        data = json.dumps(data).encode()
        headers["Content-Type"] = content_type
    elif data is not None:
        headers["Content-Type"] = content_type
        if isinstance(data, str):
            data = data.encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read()
            return json.loads(body) if body and resp.headers.get("Content-Type", "").startswith("application/json") else body
    except urllib.error.HTTPError as exc:
        print("HTTP ERROR", method, url, exc.code, exc.read().decode(errors="replace")[:500], file=sys.stderr)
        raise


def create(parent, title, ntype, mime="", content=""):
    return request("POST", "/etapi/create-note", {"parentNoteId": parent, "title": title, "type": ntype, "mime": mime, "content": content})


def add_label(note_id, name, value=""):
    return request("POST", "/etapi/attributes", {"noteId": note_id, "type": "label", "name": name, "value": value})


def main():
    state = {}
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text())
    # Parent note
    if state.get("parent"):
        try:
            request("GET", f"/etapi/notes/{state['parent']}")
        except Exception:
            state = {}
    if not state.get("parent"):
        r = create("root", "LAIN Theme", "text", "text/html", "<p>Theme installation notes for QA.</p>")
        state["parent"] = r["note"]["noteId"]
    parent = state["parent"]

    # Font note: file note with customResourceProvider
    font_bytes = (ROOT / "dist" / "fonts" / "lain-mono.woff2").read_bytes()
    if state.get("font_note"):
        try:
            request("GET", f"/etapi/notes/{state['font_note']}")
            request("PUT", f"/etapi/notes/{state['font_note']}/content", font_bytes, content_type="application/octet-stream", raw=True)
            font_id = state["font_note"]
        except Exception:
            state.pop("font_note", None)
    if not state.get("font_note"):
        r = create(parent, "LAIN Mono", "file", "application/octet-stream", "")
        font_id = r["note"]["noteId"]
        request("PUT", f"/etapi/notes/{font_id}/content", font_bytes, content_type="application/octet-stream", raw=True)
        add_label(font_id, "customResourceProvider", "fonts/lain-mono.woff2")
        state["font_note"] = font_id

    manifest = json.loads((ROOT / "dist" / "themes" / "manifest.json").read_text())
    state.setdefault("themes", {})
    for theme in manifest["themes"]:
        css = (ROOT / "dist" / theme["file"]).read_text(encoding="utf-8")
        existing = state["themes"].get(theme["id"])
        if existing:
            try:
                request("GET", f"/etapi/notes/{existing}")
                request("PUT", f"/etapi/notes/{existing}/content", css, content_type="application/octet-stream", raw=True)
                continue
            except Exception as exc:
                print("update failed, recreating:", theme["id"], repr(exc), file=sys.stderr)
                state["themes"].pop(theme["id"], None)
        r = create(parent, theme["title"], "code", "text/css", css)
        nid = r["note"]["noteId"]
        add_label(nid, "appTheme", theme["id"])
        add_label(nid, "appThemeBase", theme["base"])
        state["themes"][theme["id"]] = nid
        STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
        print("created", theme["id"], nid)

    # Optional icon pack note (for QA of manual install)
    if "--with-icons" in sys.argv:
        icon_json = (ROOT / "dist" / "icon-pack" / "manifest.json").read_text(encoding="utf-8")
        icon_font = (ROOT / "dist" / "icon-pack" / "lain-icons.woff2").read_bytes()
        if state.get("icon_pack"):
            try:
                request("GET", f"/etapi/notes/{state['icon_pack']}")
                request("PUT", f"/etapi/notes/{state['icon_pack']}/content", icon_json, content_type="application/octet-stream", raw=True)
                icon_id = state["icon_pack"]
            except Exception:
                state.pop("icon_pack", None)
        if not state.get("icon_pack"):
            r = create(parent, "LAIN Icons", "code", "application/json", icon_json)
            icon_id = r["note"]["noteId"]
            add_label(icon_id, "iconPack", "ln")
            att = request("POST", "/etapi/attachments", {"ownerId": icon_id, "role": "file", "mime": "font/woff2", "title": "lain-icons.woff2", "position": 10})
            aid = att["attachmentId"]
            request("PUT", f"/etapi/attachments/{aid}/content", icon_font, content_type="application/octet-stream", raw=True)
            state["icon_pack"] = icon_id
            state["icon_font_attachment"] = aid
            print("created icon pack", icon_id, "attachment", aid)

    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    print("installed into test Trilium; parent:", parent, "font:", font_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
