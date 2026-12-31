#!/usr/bin/env python3
"""Live QA for the LAIN 1.2 motifs: Wired pane grid, tree wires, terminal
windows, accent override and the CRT-only motion set.

Requires the disposable Trilium 0.109.x rig on :8080, tests/auth.json,
tests/etapi_token.txt and tests/installed_notes.json (fixture IDs).
"""

from __future__ import annotations

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8080"
STATE = json.loads((ROOT / "tests" / "installed_notes.json").read_text())
FIXTURE = STATE["fixture_text"]
AUTH = str(ROOT / "tests" / "auth.json")

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = ""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def put_options(page, opts: dict):
    res = page.evaluate(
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
    if res not in (200, 204):
        raise RuntimeError(f"PUT options failed: {opts} -> {res}")


def open_fixture(page):
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_selector("#root-widget", timeout=20000)
    page.wait_for_timeout(650)
    page.goto(f"{BASE}/#root/{FIXTURE}", wait_until="networkidle", timeout=60000)
    page.wait_for_selector(".note-split.visible .ck-content", timeout=20000)
    page.wait_for_timeout(1400)


def expand_lain_theme(page):
    """Make sure the LAIN Theme subtree is open so nested wire rows exist."""
    if page.locator("#left-pane .ui-fancytree span.fancytree-node", has_text="LAIN Theme").count():
        node = page.locator("#left-pane .ui-fancytree span.fancytree-node", has_text="LAIN Theme").first
        if "fancytree-expanded" not in (node.get_attribute("class") or ""):
            node.locator(".fancytree-expander").click()
            page.wait_for_timeout(500)


WIRE_GEOM = """() => {
  const nested = Array.from(document.querySelectorAll('#left-pane .ui-fancytree li > ul > li'));
  const rootLi = document.querySelector('#left-pane .ui-fancytree > li');
  const visible = nested.filter(li => li.querySelector(':scope > span') && li.getBoundingClientRect().height > 0);
  const mismatches = [];
  for (const li of visible.slice(0, 30)) {
    const span = li.querySelector(':scope > span');
    const sr = span.getBoundingClientRect(), lr = li.getBoundingClientRect();
    const a = getComputedStyle(li, '::after');
    if (a.content === 'none' || !a.height) continue;
    const tickCenter = parseFloat(a.top) + parseFloat(a.height) / 2;
    const rowCenter = sr.top + sr.height / 2 - lr.top;
    if (Math.abs(tickCenter - rowCenter) > 1) mismatches.push({rowCenter, tickCenter});
  }
  const active = document.querySelector('#left-pane .ui-fancytree span.fancytree-active');
  const activeLi = active?.closest('li');
  const activeAfter = activeLi ? getComputedStyle(activeLi, '::after') : null;
  const lastRootKid = rootLi ? Array.from(rootLi.querySelectorAll(':scope > ul > li'))
      .filter(li => getComputedStyle(li).display !== 'none').pop() : null;
  const lastBefore = lastRootKid ? getComputedStyle(lastRootKid, '::before') : null;
  return {
    nestedCount: visible.length,
    rootBeforeContent: rootLi ? getComputedStyle(rootLi, '::before').content : null,
    nestedBeforeContent: visible[0] ? getComputedStyle(visible[0], '::before').content : null,
    afterContent: visible[0] ? getComputedStyle(visible[0], '::after').content : null,
    mismatches,
    activeWireAnim: activeAfter?.animationName,
    activeWireFilter: activeAfter?.filter,
    lastVisibleHeight: lastBefore?.height,
    lastVisibleBottom: lastBefore?.bottom,
    lastVisibleLiH: lastRootKid ? lastRootKid.getBoundingClientRect().height : null,
  };
}"""


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, storage_state=AUTH)
        page = ctx.new_page()
        errors: list[str] = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1200)

        # 1. Wired CRT dark pane grid
        put_options(page, {"theme": "lain-wired-crt"})
        open_fixture(page)
        expand_lain_theme(page)
        grid = page.evaluate(
            """() => {
              const left = getComputedStyle(document.getElementById('left-pane'));
              const right = getComputedStyle(document.getElementById('right-pane'));
              const ck = getComputedStyle(document.querySelector('.note-split.visible .ck-content'));
              const layers = img => (img.match(/gradient\\(/g) || []).length;
              return {
                leftImage: left.backgroundImage,
                rightImage: right.backgroundImage,
                leftLayers: layers(left.backgroundImage),
                ckImage: ck.backgroundImage,
              };
            }"""
        )
        ok = (
            grid["leftLayers"] == 5
            and "linear-gradient" in grid["leftImage"]
            and "repeating-linear-gradient" in grid["leftImage"]
            and grid["rightImage"] == grid["leftImage"]
            and grid["ckImage"] == "none"
        )
        check("wired-crt: dark pane grid present, note surface plain", ok, json.dumps(grid))

        # 2. Tree wires in CRT
        wires = page.evaluate(WIRE_GEOM)
        ok = (
            wires["nestedCount"] > 0
            and wires["rootBeforeContent"] == "none"
            and wires["nestedBeforeContent"] not in ("none", "")
            and wires["afterContent"] not in ("none", "")
            and not wires["mismatches"]
            and wires["activeWireAnim"] == "lain-wire-pulse"
            and "drop-shadow" in (wires["activeWireFilter"] or "")
            and float(wires["lastVisibleHeight"].replace("px", "")) < float(wires["lastVisibleLiH"])
        )
        check("wired-crt: nested tree wires aligned, terminated, active pulse", ok, json.dumps(wires))

        # 3. Wire hover pulse
        first_row = page.locator("#left-pane .ui-fancytree li > ul > li > span.fancytree-node").first
        first_row.hover()
        page.wait_for_timeout(80)
        wire_hover = first_row.evaluate("el => getComputedStyle(el.closest('li'), '::after').animationName")
        check("wired-crt: hovered tree wire pulses", wire_hover == "lain-wire-pulse", wire_hover)

        # 4. Slash command popup title strip
        editor = page.locator(".note-split.visible .ck-content")
        editor.click()
        page.keyboard.press("Control+End")
        page.keyboard.press("Enter")
        page.keyboard.type("/")
        page.wait_for_timeout(600)
        slash = page.evaluate(
            """() => {
              const el = document.querySelector('.dropdown-menu.slash-command-menu');
              if (!el) return null;
              const before = getComputedStyle(el, '::before');
              const s = getComputedStyle(el);
              return {
                content: before.content,
                display: before.display,
                height: before.height,
                bg: before.backgroundColor,
                beforeAnim: before.animationName,
                flexDirection: s.display === 'flex' ? s.flexDirection : null,
                shadow: s.boxShadow,
              };
            }"""
        )
        ok = (
            slash is not None
            and slash["content"] == '"LAIN://COMMAND"'
            and slash["display"] == "flex"
            and slash["height"] == "24px"
            and slash["bg"] == "rgb(7, 10, 12)"
            and slash["beforeAnim"] in ("lain-flicker", "lain-hover-glitch")
            and "16px -6px" in (slash["shadow"] or "")
        )
        check("wired-crt: slash-command popup wears terminal titlebar", ok, json.dumps(slash))
        page.keyboard.press("Escape")
        page.wait_for_timeout(150)
        # Remove the test slash + paragraph in the disposable fixture.
        page.keyboard.press("Control+z")
        page.keyboard.press("Control+z")
        page.wait_for_timeout(400)

        # 5. Quick-search popup title strip
        page.locator("#left-pane .quick-search .cm-content").click()
        page.keyboard.type("wired")
        page.wait_for_timeout(200)
        page.keyboard.press("Enter")
        page.wait_for_timeout(1400)
        qs = page.evaluate(
            """() => {
              const el = document.querySelector('.dropdown-menu.quick-search-menu');
              if (!el) return null;
              const before = getComputedStyle(el, '::before');
              const s = getComputedStyle(el);
              return {
                content: before.content,
                display: before.display,
                height: before.height,
                padding: s.padding,
                beforeAnim: before.animationName,
                shadow: s.boxShadow,
              };
            }"""
        )
        ok = (
            qs is not None
            and qs["content"] == '"LAIN://QUICK SEARCH"'
            and qs["display"] == "flex"
            and qs["height"] == "24px"
            and qs["padding"] == "0px"
            and "lain-flicker" in (qs["beforeAnim"] or "")
            and "16px -6px" in (qs["shadow"] or "")
        )
        check("wired-crt: quick-search results wear terminal titlebar", ok, json.dumps(qs))
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
        page.locator("#left-pane .quick-search .cm-content").click()
        page.keyboard.press("Control+a")
        page.keyboard.press("Backspace")
        page.wait_for_timeout(200)
        page.mouse.move(720, 500)

        # 6. Options dialog: stock button-only header and working close
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(500)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="Options").first.click()
        page.wait_for_selector(".modal.options-dialog.show", timeout=10000)
        page.wait_for_timeout(900)
        options = page.evaluate(
            """() => {
              const modal = document.querySelector('.modal.options-dialog.show');
              const header = modal?.querySelector('.modal-header');
              const close = modal?.querySelector('.btn-close');
              if (!header || !close) return null;
              const b = getComputedStyle(header, '::before');
              const s = getComputedStyle(header);
              const r = close.getBoundingClientRect();
              const hit = document.elementsFromPoint(r.x + r.width / 2, r.y + r.height / 2)
                .slice(0, 3).map(e => (e.className || '').toString());
              return {
                beforeContent: b.content, headerBg: s.backgroundColor,
                close: {w: Math.round(r.width), h: Math.round(r.height)},
                hit,
              };
            }"""
        )
        page.locator(".modal.options-dialog.show .btn-close").click()
        page.wait_for_timeout(700)
        closed = page.locator(".modal.options-dialog.show").count() == 0
        ok = (
            options is not None
            and options["beforeContent"] == "none"
            and options["headerBg"] == "rgba(0, 0, 0, 0)"
            and options["close"] == {"w": 22, "h": 22}
            and options["hit"][0].find("btn-close") >= 0
            and closed
        )
        check("wired-crt: options dialog keeps button-only header and closes", ok, json.dumps({**options, "closed": closed}))

        # 7. Standard dialog headers wear terminal LEDs
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(500)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="About Trilium Notes").first.click()
        page.wait_for_timeout(900)
        modal = page.evaluate(
            """() => {
              const header = document.querySelector('.modal.show .modal-header');
              if (!header) return null;
              const b = getComputedStyle(header, '::before');
              const s = getComputedStyle(header);
              return {
                content: b.content,
                display: b.display,
                width: b.width,
                height: b.height,
                boxShadow: b.boxShadow,
                anim: b.animationName,
                bg: s.backgroundColor,
              };
            }"""
        )
        ok = (
            modal is not None
            and modal["content"] == '""'
            and modal["display"] == "block"
            and modal["width"] == "6px"
            and modal["height"] == "6px"
            and "10px 0px" in modal["boxShadow"]
            and "20px 0px" in modal["boxShadow"]
            and "lain-flicker" in (modal["anim"] or "")
            and modal["bg"] == "rgb(7, 10, 12)"
        )
        check("wired-crt: standard dialog headers wear terminal LEDs", ok, json.dumps(modal))
        page.locator(".modal.show .btn-close").first.click()
        page.wait_for_timeout(700)

        # 8. Zen mode reveals the sticky title header for big-title notes
        open_fixture(page)
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(400)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="Zen mode").first.click()
        page.wait_for_timeout(800)
        zen = page.evaluate(
            """() => {
              const row = document.querySelector('.note-split.visible .title-row');
              const widget = row?.querySelector('.note-title-widget');
              const input = row?.querySelector('.note-title-widget input');
              if (!row || !widget || !input) return null;
              const s = getComputedStyle(widget);
              const r = input.getBoundingClientRect();
              return {
                bodyZen: document.body.classList.contains('zen'),
                rowCls: row.className,
                opacity: s.opacity,
                pointerEvents: s.pointerEvents,
                value: input.value,
                inputWidth: Math.round(r.width),
                inputVisible: r.width > 20 && r.height > 5,
              };
            }"""
        )
        check(
            "wired-crt: zen mode shows the title header",
            zen is not None
            and zen["bodyZen"]
            and "hide-title" in (zen["rowCls"] or "")
            and zen["opacity"] == "1"
            and zen["pointerEvents"] == "auto"
            and zen["inputVisible"]
            and bool(zen["value"]),
            json.dumps(zen),
        )
        page.locator(".close-zen-container button").first.click()
        page.wait_for_timeout(600)

        # 9. Hover glitch on chrome only, and absent in Balanced
        launcher_btn = page.locator("#launcher-pane .launcher-button").first
        launcher_btn.hover()
        page.wait_for_timeout(70)
        hover = page.evaluate(
            """() => {
              const btn = document.querySelector('#launcher-pane .launcher-button');
              const ck = document.querySelector('.note-split.visible .ck-content');
              return {
                launcher: btn ? getComputedStyle(btn).animationName : null,
                ck: ck ? getComputedStyle(ck).animationName : null,
              };
            }"""
        )
        check(
            "wired-crt: hover glitches chrome, never note content",
            hover["launcher"] == "lain-hover-glitch" and hover["ck"] == "none",
            json.dumps(hover),
        )

        put_options(page, {"theme": "lain-wired-balanced"})
        open_fixture(page)
        expand_lain_theme(page)
        bal = page.evaluate(
            """() => {
              const left = getComputedStyle(document.getElementById('left-pane'));
              const active = document.querySelector('#left-pane .ui-fancytree span.fancytree-active');
              const li = active?.closest('li');
              const any = document.querySelector('#left-pane .ui-fancytree li > ul > li');
              return {
                paneImage: left.backgroundImage,
                wireContent: any ? getComputedStyle(any, '::before').content : null,
                wireAnim: li ? getComputedStyle(li, '::after').animationName : null,
              };
            }"""
        )
        page.locator("#launcher-pane .launcher-button").first.hover()
        page.wait_for_timeout(70)
        bal_hover = page.evaluate("getComputedStyle(document.querySelector('#launcher-pane .launcher-button')).animationName")
        ok = (
            bal["paneImage"] == "none"
            and bal["wireContent"] not in (None, "none", "")
            and bal["wireAnim"] == "none"
            and bal_hover == "none"
        )
        check("wired-balanced: static wires, no pane grid, no motion", ok, json.dumps({**bal, "hover": bal_hover}))

        # 8. Auto CRT dark follows the OS scheme into the dark grid
        put_options(page, {"theme": "lain-auto-crt"})
        page.emulate_media(color_scheme="dark")
        open_fixture(page)
        auto_dark = page.evaluate(
            """() => {
              const left = getComputedStyle(document.getElementById('left-pane'));
              return {bodyClass: document.body.className, layers: (left.backgroundImage.match(/gradient\\(/g) || []).length};
            }"""
        )
        check(
            "auto-crt: OS dark gets Wired pane grid",
            "dark-theme" in auto_dark["bodyClass"] and auto_dark["layers"] == 5,
            json.dumps(auto_dark),
        )
        page.emulate_media(color_scheme="light", reduced_motion="reduce")

        # 8b. Accent variant retints the Wired CRT grid/glow without touching red
        put_options(page, {"theme": "lain-wired-crt-green"})
        open_fixture(page)
        accent = page.evaluate(
            """() => {
              const s = getComputedStyle(document.body);
              const left = getComputedStyle(document.getElementById('left-pane'));
              return {
                accent: s.getPropertyValue('--lain-teal').trim().toUpperCase(),
                glow: s.getPropertyValue('--lain-glow').trim(),
                red: s.getPropertyValue('--lain-red').trim().toUpperCase(),
                layers: (left.backgroundImage.match(/gradient\\(/g) || []).length,
                gridText: left.backgroundImage,
              };
            }"""
        )
        check(
            "wired-crt-green: accent retints glow + pane grid, red unchanged",
            accent["accent"] == "#7EDB9B"
            and accent["glow"] == "rgba(126, 219, 155, 0.4)"
            and accent["red"] == "#FF5D5D"
            and accent["layers"] == 5
            and (
                "126, 219, 155" in accent["gridText"]
                or "0.494118 0.858823 0.607843" in accent["gridText"]
            ),
            json.dumps(accent),
        )

        # 9. Reduced motion switches off the new motion set
        put_options(page, {"theme": "lain-wired-crt"})
        open_fixture(page)
        page.locator("#launcher-pane .launcher-button").first.hover()
        page.wait_for_timeout(80)
        rm = page.evaluate(
            """() => {
              const btn = document.querySelector('#launcher-pane .launcher-button');
              const active = document.querySelector('#left-pane .ui-fancytree span.fancytree-active');
              const li = active?.closest('li');
              return {
                launcherName: getComputedStyle(btn).animationName,
                launcherDuration: getComputedStyle(btn).animationDuration,
                wireDuration: li ? getComputedStyle(li, '::after').animationDuration : null,
              };
            }"""
        )
        ok = (
            rm["launcherName"] == "none"
            or rm["launcherDuration"] in ("0s", "1e-06s")
        ) and (rm["wireDuration"] in ("0s", "1e-06s"))
        check("wired-crt: reduced-motion stops wire/hover motion", ok, json.dumps(rm))
        page.emulate_media(reduced_motion="no-preference")

        # 10. Print clears the dark pane grid
        page.emulate_media(media="print")
        page.wait_for_timeout(400)
        pr = page.evaluate(
            """() => ({
              left: getComputedStyle(document.getElementById('left-pane')).backgroundImage,
              right: getComputedStyle(document.getElementById('right-pane')).backgroundImage,
            })"""
        )
        check("print: dark pane grid removed", pr["left"] == "none" and pr["right"] == "none", json.dumps(pr))
        page.emulate_media(media="screen")

        check("no console errors during motif checks", not errors, "; ".join(errors[:3]))

        put_options(page, {"theme": "lain-wired-balanced"})
        ctx.close()
        browser.close()

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\nMotif QA: {passed}/{len(results)} checks passed.")
    (ROOT / "tests" / "qa_motifs_results.json").write_text(
        json.dumps([{"name": n, "ok": o, "detail": d} for n, o, d in results], indent=2) + "\n"
    )
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
