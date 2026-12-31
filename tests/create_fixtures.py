#!/usr/bin/env python3
"""Create the two QA fixture notes used by the screenshots and functional checks.

Run after tests/install_to_instance.py. The fixtures live under their own
"LAIN Fixtures" root note so the theme list stays collapsed in screenshots;
tests/installed_notes.json is rewritten with the fixture IDs. Requires a local
Trilium 0.109.x instance on :8080, demo content initialised, and
tests/etapi_token.txt.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8080"
STATE_FILE = ROOT / "tests" / "installed_notes.json"
TOKEN = (ROOT / "tests" / "etapi_token.txt").read_text().strip()

RICH_TEXT = """<h1>Wired / Real World</h1>
<p>Present day. Present time. This is a fixture note for checking the theme. It contains <strong>bold</strong>, <em>italic</em>, <code>inline_code()</code> and a <a href="https://example.org">teal external link</a>.</p>
<h2>Protocol notes</h2>
<p>Notes should stay quiet and readable while the chrome carries the signal. <span style="color:#b3261e">A user-coloured phrase</span> and <mark>a highlighted phrase</mark> should remain legible.</p>
<blockquote><p>Close the world, open the nExt. If you are not remembered, you never existed.</p></blockquote>
<aside class="admonition note"><p><strong>Note</strong> — the Wired is not a place, it is a protocol.</p></aside>
<aside class="admonition warning"><p><strong>Warning</strong> — do not confuse the map with the territory.</p></aside>
<h3>Layers</h3>
<ul><li>Layer 00 — Real World</li><li>Layer 01 — Wired</li><li>Layer 02 — Protocol 7</li></ul>
<ol><li>Be careful</li><li>Observe the signal</li><li>Do not disappear</li></ol>
<table><thead><tr><th>Layer</th><th>Signal</th><th>State</th></tr></thead><tbody><tr><td>00</td><td>Red</td><td>Real World</td></tr><tr><td>01</td><td>Teal</td><td>Wired</td></tr><tr><td>02</td><td>Amber</td><td>Observation</td></tr></tbody></table>
<hr>
<h4>Terminal readout</h4>
<pre><code class="language-text-x-javascript">// handshake with the Wired
const protocol = 7;
function connect(user) {
  if (!user.conscious) return "disconnected";
  return `linked: ${user.name}`;
}
console.log(connect({ name: "lain", conscious: true }));</code></pre>
<p>A final line with <a class="reference-link" href="#root">a reference link</a> and a footnote marker.</p>"""

CODE = """// LAIN fixture — code note
const wire = {
  layer: 1,
  signal: "teal",
  active: true,
  nodes: ["lain", "alice", "protocol-7"],
};

async function connect(node) {
  /* handshake */
  const response = await fetch(`/wired/${node}?layer=${wire.layer}`);
  if (!response.ok) throw new Error("signal lost");
  return response.json();
}

connect(wire.nodes[0]).then((data) => console.log(data));
"""


def etapi(method, path, data=None):
    headers = {"Authorization": TOKEN}
    if data is not None:
        data = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
        return json.loads(body) if body else None


def main():
    state = json.loads(STATE_FILE.read_text())
    found_parent = etapi("GET", "/etapi/notes?search=" + urllib.parse.quote('note.title="LAIN Fixtures"'))["results"]
    if found_parent:
        parent = found_parent[0]["noteId"]
    else:
        parent = etapi(
            "POST",
            "/etapi/create-note",
            {
                "parentNoteId": "root",
                "title": "LAIN Fixtures",
                "type": "text",
                "mime": "text/html",
                "content": "<p>Disposable QA fixture notes for the LAIN theme family.</p>",
            },
        )["note"]["noteId"]
    state["fixtures_parent"] = parent
    for key, title, ntype, mime, content in [
        ("fixture_text", "LAIN Fixture — Text", "text", "text/html", RICH_TEXT),
        ("fixture_code", "LAIN Fixture — Code", "code", "text/javascript", CODE),
    ]:
        found = etapi("GET", "/etapi/notes?search=" + urllib.parse.quote(f'note.title="{title}"'))
        for old in found["results"]:
            etapi("DELETE", f"/etapi/notes/{old['noteId']}")
        nid = etapi(
            "POST",
            "/etapi/create-note",
            {"parentNoteId": parent, "title": title, "type": ntype, "mime": mime, "content": content},
        )["note"]["noteId"]
        state[key] = nid
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    print("fixtures:", state["fixture_text"], state["fixture_code"])


if __name__ == "__main__":
    main()
