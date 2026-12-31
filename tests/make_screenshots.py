#!/usr/bin/env python3
"""Generate the versioned screenshot set in docs/screenshots/<version>/ against live Trilium 0.109.1."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VERSION = json.loads((ROOT / "dist" / "themes" / "manifest.json").read_text())["version"]
OUT = ROOT / "docs" / "screenshots" / f"v{VERSION}"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8080"
STATE = json.loads((ROOT / "tests" / "installed_notes.json").read_text())
AUTH = str(ROOT / "tests" / "auth.json")
FIXTURE = STATE["fixture_text"]
CODE = STATE["fixture_code"]


TOKEN = (ROOT / "tests" / "etapi_token.txt").read_text().strip()


def etapi(method: str, path: str, data=None, raw: bool = False):
    headers = {"Authorization": TOKEN}
    if data is not None:
        if raw:
            headers["Content-Type"] = "application/octet-stream"
            if isinstance(data, str):
                data = data.encode()
        else:
            headers["Content-Type"] = "application/json"
            data = json.dumps(data).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
        return (
            json.loads(body)
            if body and resp.headers.get("Content-Type", "").startswith("application/json")
            else body
        )


def find_calendar_root() -> str:
    """Locate the demo calendar note (its ID is generated per demo vault)."""
    query = urllib.parse.quote('note.title="Journal" #calendarRoot')
    results = etapi("GET", f"/etapi/notes?search={query}")["results"]
    if not results:
        raise RuntimeError("Could not find the demo Journal calendar note (#calendarRoot)")
    return results[0]["noteId"]


JOURNAL = find_calendar_root()


def put_options(page, opts: dict):
    page.evaluate(
        """async (opts) => {
          const res = await fetch(window.glob.baseApiUrl + 'options', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json', 'x-csrf-token': window.glob.csrfToken },
            body: JSON.stringify(opts)
          });
          return res.status;
        }""",
        opts,
    )


def close_all_tabs(page):
    for _ in range(80):
        closers = page.locator(".note-tab .note-tab-close")
        if closers.count() <= 1:
            break
        # Prefer closing background tabs so the active editor stays mounted.
        target = page.locator(".note-tab:not([active]) .note-tab-close")
        if target.count() == 0:
            target = closers
        try:
            target.last.click(timeout=1200)
        except Exception:
            page.evaluate(
                "() => { const els = document.querySelectorAll('.note-tab .note-tab-close'); els[els.length - 1]?.click(); }"
            )
        page.wait_for_timeout(220)
    page.evaluate("document.querySelector('#left-pane .tree')?.scrollTo({ top: 0 })")
    page.mouse.move(900, 520)
    page.wait_for_timeout(500)


def prepare(page, theme: str, scheme: str = "light", extra_options: dict | None = None, mobile: bool = False):
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1300)
    opts = {"theme": theme, "layoutOrientation": "vertical"}
    if extra_options:
        opts.update(extra_options)
    put_options(page, opts)
    if mobile:
        page.context.add_cookies([{"name": "trilium-device", "value": "mobile", "domain": "127.0.0.1", "path": "/"}])
    page.emulate_media(color_scheme=scheme)
    page.reload(wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1800)


def collapse_theme_tree(page):
    node = page.locator("#left-pane .ui-fancytree span.fancytree-node", has_text="LAIN Theme").first
    if node.count() and "fancytree-expanded" in (node.get_attribute("class") or ""):
        node.locator(".fancytree-expander").click()
        page.wait_for_timeout(400)


def open_note(page, note_id: str, wait_ms: int = 2200):
    close_all_tabs(page)
    collapse_theme_tree(page)
    page.goto(f"{BASE}/#root/{note_id}", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(wait_ms)
    # Leave only the note we came for; the placeholder "New tab" tab closes
    # once a real note is active.
    for _ in range(12):
        extra = page.locator(".note-tab:not([active]) .note-tab-close")
        if extra.count() == 0:
            break
        try:
            extra.first.click(timeout=1000)
        except Exception:
            page.evaluate("document.querySelector('.note-tab:not([active]) .note-tab-close')?.click()")
        page.wait_for_timeout(220)
    page.mouse.move(760, 520)
    # Snap the scrolled tree so the top visible row is never clipped in half.
    page.evaluate(
        """() => {
          const tree = document.querySelector('#left-pane .tree');
          if (!tree) return;
          const top = tree.getBoundingClientRect().top;
          const rows = Array.from(tree.querySelectorAll('.fancytree-node'))
            .map((node) => ({ node, r: node.getBoundingClientRect() }))
            .filter((x) => x.r.height > 0)
            .sort((a, b) => a.r.top - b.r.top);
          const clipped = rows.find((x) => x.r.top < top - 0.5 && x.r.bottom > top + 1);
          if (clipped) tree.scrollTop -= top - clipped.r.top;
        }"""
    )
    page.wait_for_timeout(450)


def shot(page, name: str, full: bool = False):
    path = OUT / name
    page.screenshot(path=str(path), full_page=full)
    print("wrote", path.relative_to(ROOT), path.stat().st_size)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, storage_state=AUTH, color_scheme="light")
        page = ctx.new_page()
        page.on("dialog", lambda d: d.dismiss())

        # 01 / 02 — balanced themes, rich text fixture
        prepare(page, "lain-real-balanced")
        open_note(page, FIXTURE)
        shot(page, "01-real-world-balanced-text.png")

        prepare(page, "lain-wired-balanced")
        open_note(page, FIXTURE)
        shot(page, "02-wired-balanced-text.png")

        # 03 / 04 — CRT themes, rich text fixture
        prepare(page, "lain-real-crt")
        open_note(page, FIXTURE)
        shot(page, "03-real-world-crt-text.png")

        prepare(page, "lain-wired-crt")
        open_note(page, FIXTURE)
        shot(page, "04-wired-crt-text.png")

        # 05 / 06 — CRT empty states (close every tab)
        prepare(page, "lain-real-crt")
        close_all_tabs(page)
        page.wait_for_timeout(900)
        shot(page, "05-real-world-crt-empty.png")

        prepare(page, "lain-wired-crt")
        close_all_tabs(page)
        page.wait_for_timeout(900)
        shot(page, "06-wired-crt-empty.png")

        # 07 — code note with LAIN syntax palette
        prepare(page, "lain-wired-balanced")
        open_note(page, CODE)
        shot(page, "07-wired-balanced-code.png")

        # 08 — calendar / collection view
        open_note(page, JOURNAL)
        shot(page, "08-wired-calendar.png")

        # 09 — bundled font specimen + optional icon pack sample (injected overlay)
        open_note(page, FIXTURE)
        icon_names = [
            "terminal", "device-desktop", "ghost", "network", "topology-star-3", "circuit-terminal",
            "robot", "eye", "antenna-bars-4", "cpu", "school", "mood-kid",
        ]
        spec = page.evaluate(
            """async (icons) => {
              const panel = document.createElement('div');
              panel.id = 'lain-specimen';
              panel.style.cssText = 'position:fixed;left:470px;top:150px;z-index:99999;width:620px;background:var(--lain-bg-elevated);border:2px solid var(--lain-red);box-shadow:8px 8px 0 var(--lain-shadow);padding:18px 20px;color:var(--lain-fg);';
              panel.innerHTML = `
                <div style="font-family:var(--lain-mono);font-size:11px;letter-spacing:.1em;color:var(--lain-red);margin-bottom:10px;">LAIN MONO // DEPARTURE MONO 1.500 // SIL OFL 1.1</div>
                <div style="font-family:var(--lain-mono);font-size:22px;line-height:1.15;color:var(--lain-fg-strong);margin-bottom:8px;">PRESENT DAY, PRESENT TIME.<br>CLOSE THE WORLD, OPEN THE nExt.</div>
                <div style="font-family:var(--lain-mono);font-size:11px;line-height:1.7;letter-spacing:.03em;color:var(--lain-fg-muted);margin-bottom:14px;">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz 0123456789<br>!@#$%^&amp;*()_+-=[]{};:&lt;&gt;?/\\|~</div>
                <div style="height:1px;background:var(--lain-border);margin-bottom:12px;"></div>
                <div style="font-family:var(--lain-mono);font-size:11px;letter-spacing:.1em;color:var(--lain-teal);margin-bottom:10px;">LAIN ICONS // OPTIONAL PACK // PREFIX ln</div>
                <div id="lain-specimen-icons" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px 10px;"></div>`;
              const grid = panel.querySelector('#lain-specimen-icons');
              for (const n of icons) {
                const cell = document.createElement('div');
                cell.style.cssText = 'display:flex;align-items:center;gap:8px;min-width:0;';
                const i = document.createElement('i');
                i.className = 'ln ln-' + n;
                i.style.cssText = 'font-size:22px;line-height:1;color:var(--lain-teal);flex:none;';
                const t = document.createElement('span');
                t.textContent = n;
                t.style.cssText = 'font-family:var(--lain-mono);font-size:10px;letter-spacing:.01em;color:var(--lain-fg-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;';
                cell.append(i, t);
                grid.append(cell);
              }
              document.body.append(panel);
              try { await document.fonts.load('22px "LAIN Mono"'); } catch (e) {}
              try { await document.fonts.load('22px "trilium-icon-pack-ln"'); } catch (e) {}
              await document.fonts.ready;
              const missing = icons.filter((n) => {
                const i = panel.querySelector('.ln-' + n);
                const content = getComputedStyle(i, '::before').content;
                return !content || content === 'none' || content === '""';
              });
              return {
                monoLoaded: document.fonts.check('22px "LAIN Mono"'),
                iconsLoaded: document.fonts.check('22px "trilium-icon-pack-ln"'),
                missing,
              };
            }""",
            icon_names,
        )
        if not spec["iconsLoaded"] or spec["missing"]:
            raise RuntimeError(
                "LAIN icon pack is not rendering in the test instance; run "
                "tests/install_to_instance.py --with-icons before screenshots: "
                f"{spec}"
            )
        page.wait_for_timeout(500)
        page.locator("#lain-specimen").screenshot(path=str(OUT / "14-lain-font-and-icons.png"))
        spec_path = OUT / "14-lain-font-and-icons.png"
        print("wrote", spec_path.relative_to(ROOT), spec_path.stat().st_size)
        page.evaluate("document.getElementById('lain-specimen')?.remove()")

        # 10 — options dialog (appearance + theme picker)
        open_note(page, FIXTURE)
        page.locator("#launcher-pane button.bx-cog").first.click()
        page.wait_for_timeout(1200)
        shot(page, "09-wired-options.png")

        # 10 — global menu + theme submenu
        prepare(page, "lain-wired-balanced")
        open_note(page, FIXTURE)
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(400)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="Theme").first.hover()
        page.wait_for_timeout(650)
        shot(page, "10-theme-menu.png")

        # 11 — Auto theme following OS, dark and light without changing the theme
        prepare(page, "lain-auto-balanced", scheme="light")
        open_note(page, FIXTURE)
        page.emulate_media(color_scheme="dark")
        page.wait_for_timeout(800)
        shot(page, "11-auto-balanced-dark.png")

        # 12 — horizontal launcher layout
        prepare(page, "lain-wired-balanced", extra_options={"layoutOrientation": "horizontal"})
        open_note(page, FIXTURE)
        shot(page, "12-wired-balanced-horizontal.png")

        # 15 — zen mode restores the sticky title row
        prepare(page, "lain-wired-balanced")
        open_note(page, FIXTURE)
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(400)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="Zen mode").first.click()
        page.wait_for_timeout(900)
        shot(page, "15-wired-balanced-zen.png")
        page.locator(".close-zen-container button").first.click()
        page.wait_for_timeout(600)

        # 16 — slash command palette wears a terminal title strip
        prepare(page, "lain-wired-crt")
        open_note(page, FIXTURE)
        fixture_backup = etapi("GET", f"/etapi/notes/{FIXTURE}/content")
        editor = page.locator(".note-split.visible .ck-content")
        page.mouse.move(1200, 820)
        editor.click()
        page.keyboard.press("Control+End")
        page.keyboard.press("Enter")
        page.keyboard.type("/")
        page.wait_for_timeout(2400)
        shot(page, "16-wired-crt-command-palette.png")
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        # Restore the disposable fixture regardless of editor undo timing.
        etapi("PUT", f"/etapi/notes/{FIXTURE}/content", fixture_backup, raw=True)
        page.wait_for_timeout(200)

        # 17-19 — accent previews on Wired CRT
        for filename, theme_id in (
            ("17-wired-crt-green.png", "lain-wired-crt-green"),
            ("18-wired-crt-amber.png", "lain-wired-crt-amber"),
            ("19-wired-crt-violet.png", "lain-wired-crt-violet"),
        ):
            prepare(page, theme_id)
            open_note(page, FIXTURE)
            shot(page, filename)

        # 13 — mobile layout
        ctx.close()
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, storage_state=AUTH, color_scheme="light")
        page = ctx.new_page()
        prepare(page, "lain-wired-balanced", mobile=True)
        open_note(page, FIXTURE)
        shot(page, "13-wired-balanced-mobile.png")

        # restore test instance defaults (desktop / vertical / wired balanced) — no need to keep mobile cookie in auth.json
        ctx.close()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, storage_state=AUTH, color_scheme="light")
        page = ctx.new_page()
        prepare(page, "lain-wired-balanced", extra_options={"layoutOrientation": "vertical"})
        ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
