#!/usr/bin/env python3
"""Functional QA against a live Trilium 0.109.1 test instance.

Covers: every theme/accent install, persistence, base stylesheet selection,
live UI switching, Auto OS-follow + live OS flip, font route + fallback, CRT
guardrails, reduced-motion, contrast settings, and print/PDF colours.

Requires: local test server on :8080, tests/auth.json, tests/installed_notes.json,
tests/etapi_token.txt and the generated themes installed (tests/install_to_instance.py).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from tokens import THEMES, full_tokens  # noqa: E402

BASE = "http://127.0.0.1:8080"
STATE = json.loads((ROOT / "tests" / "installed_notes.json").read_text())
FIXTURE = STATE["fixture_text"]
AUTH = str(ROOT / "tests" / "auth.json")

EXPECT = {}
for _theme in THEMES:
    if _theme["mode"] == "real":
        _base = ("light", "#F3F1EA", "theme-next-light.css")
    elif _theme["mode"] == "wired":
        _base = ("dark", "#0C1114", "theme-next-dark.css")
    else:
        _base = ("auto", None, "theme-next-")
    EXPECT[_theme["id"]] = (*_base, _theme["accent"])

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


def page_info(page):
    return page.evaluate(
        """() => {
          const s = getComputedStyle(document.body);
          return {
            theme: document.body.getAttribute('data-theme-id'),
            bodyClass: document.body.className,
            bg: s.getPropertyValue('--main-background-color').trim(),
            lainBg: s.getPropertyValue('--lain-bg').trim(),
            accent: s.getPropertyValue('--lain-teal').trim(),
            style: s.getPropertyValue('--theme-style').trim(),
            auto: s.getPropertyValue('--theme-style-auto').trim(),
            links: Array.from(document.querySelectorAll('link[data-theme-stylesheet]')).map(l => l.getAttribute('href') || ''),
            fontLoaded: document.fonts.check('12px "LAIN Mono"'),
          };
        }"""
    )


def wait_theme(page, theme: str, timeout=5000):
    page.wait_for_function("(t) => document.body.getAttribute('data-theme-id') === t", arg=theme, timeout=timeout)


def open_fixture(page):
    """Full boot, then hash-navigate to the rich-text fixture; waits for the editor."""
    page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
    page.wait_for_selector("#root-widget", timeout=20000)
    page.wait_for_timeout(650)
    page.goto(f"{BASE}/#root/{FIXTURE}", wait_until="networkidle", timeout=60000)
    page.wait_for_selector(".note-split.visible .ck-content", timeout=20000)
    page.wait_for_timeout(1500)


def reload_fixture(page):
    page.reload(wait_until="networkidle", timeout=60000)
    page.wait_for_selector(".note-split.visible .ck-content", timeout=20000)
    page.wait_for_timeout(1200)


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, storage_state=AUTH, color_scheme="light")
        page = ctx.new_page()
        console_errors: list[str] = []
        failed_requests: list[str] = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: failed_requests.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        # ensure desktop/vertical QA defaults
        put_options(page, {"layoutOrientation": "vertical"})

        # 1. Install / select / persist every theme and accent
        for theme, (expected_style, expected_bg, base_part, accent) in EXPECT.items():
            light_accent = full_tokens("real", accent)["teal"]
            dark_accent = full_tokens("wired", accent)["teal"]
            put_options(page, {"theme": theme})
            open_fixture(page)
            info = page_info(page)
            if theme.startswith("lain-auto"):
                page.emulate_media(color_scheme="light")
                page.wait_for_timeout(600)
                info = page_info(page)
                base_ok = any(base_part in l for l in info["links"]) and any("theme-next-dark.css" in l for l in info["links"])
                mode_ok = (
                    info["style"] == "light"
                    and info["bg"] == "#F3F1EA"
                    and info["accent"].upper() == light_accent
                    and info["auto"] == "true"
                )
                check(f"{theme}: auto base + light default", base_ok and mode_ok, json.dumps(info))
                # live OS flip to dark without reload
                page.emulate_media(color_scheme="dark")
                page.wait_for_timeout(700)
                dark = page_info(page)
                dark_ok = (
                    dark["style"] == "dark"
                    and dark["bg"] == "#0C1114"
                    and dark["accent"].upper() == dark_accent
                    and "dark-theme" in dark["bodyClass"]
                )
                check(f"{theme}: follows OS light -> dark live", dark_ok, json.dumps(dark))
                page.emulate_media(color_scheme="light")
                page.wait_for_timeout(700)
                back = page_info(page)
                check(
                    f"{theme}: follows OS dark -> light live",
                    back["style"] == "light" and back["bg"] == "#F3F1EA" and back["accent"].upper() == light_accent,
                    json.dumps(back),
                )
                # persistence
                page.emulate_media(color_scheme="dark")
                reload_fixture(page)
                persisted = page_info(page)
                check(
                    f"{theme}: applies in dark after reload + persists",
                    persisted["theme"] == theme and persisted["bg"] == "#0C1114" and persisted["accent"].upper() == dark_accent,
                    persisted["theme"] or "none",
                )
                page.emulate_media(color_scheme="light")
            else:
                expected_accent = light_accent if expected_style == "light" else dark_accent
                ok = (
                    info["theme"] == theme
                    and info["style"] == expected_style
                    and info["bg"] == expected_bg
                    and info["accent"].upper() == expected_accent
                    and any(base_part in l for l in info["links"])
                    and info["fontLoaded"]
                )
                check(f"{theme}: install, base, variables, font", ok, json.dumps(info))
                reload_fixture(page)
                persisted = page_info(page)
                check(
                    f"{theme}: persists after reload",
                    persisted["theme"] == theme and persisted["bg"] == expected_bg and persisted["accent"].upper() == expected_accent,
                    persisted["theme"] or "none",
                )
        check("no console errors during theme passes", not console_errors, "; ".join(console_errors[:3]))
        check("no failed requests during theme passes", not failed_requests, "; ".join(failed_requests[:3]))

        # 2. Live theme switch via the real UI menu (no reload)
        put_options(page, {"theme": "lain-real-balanced"})
        open_fixture(page)
        page.locator("#launcher-pane .global-menu-button").click()
        page.wait_for_timeout(500)
        page.locator(".dropdown-menu.show .dropdown-item", has_text="Theme").first.hover()
        page.wait_for_timeout(600)
        target = page.locator(".dropdown-menu.show .dropdown-item").filter(
            has_text=re.compile(r"^LAIN // Wired — CRT$")
        )
        target.click()
        try:
            wait_theme(page, "lain-wired-crt", timeout=6000)
            live = page_info(page)
            check("live UI switch Real World -> Wired CRT", live["bg"] == "#0C1114" and live["style"] == "dark", json.dumps(live))
        except Exception as exc:
            check("live UI switch Real World -> Wired CRT", False, f"timeout: {exc}")

        # 3. CRT guardrails
        page.wait_for_timeout(800)
        guard = page.evaluate(
            """() => {
              const split = document.querySelector('.note-split.visible');
              const ck = document.querySelector('.note-split.visible .ck-content');
              const launcher = document.getElementById('launcher-pane');
              const menu = document.querySelector('#launcher-pane .global-menu-button');
              const before = getComputedStyle(split, '::before');
              const after = getComputedStyle(split, '::after');
              const rect = ck.getBoundingClientRect();
              const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + 40);
              const s = (el, pseudo) => getComputedStyle(el, pseudo || null);
              return {
                beforePE: before.pointerEvents,
                afterPE: after.pointerEvents,
                beforeZ: before.zIndex,
                ckBgImage: s(ck).backgroundImage,
                ckTextShadow: s(ck).textShadow,
                launcherBgImage: s(launcher).backgroundImage.slice(0, 80),
                contentHitInsideCk: !!(hit && (hit === ck || ck.contains(hit))),
                menuAnim: s(menu).animationName,
                menuFilter: s(menu).filter,
                splitAfterBorder: after.borderColor,
                splitAfterWidth: after.borderTopWidth,
              };
            }"""
        )
        ok = (
            guard["beforePE"] == "none"
            and guard["afterPE"] == "none"
            and guard["ckBgImage"] == "none"
            and guard["ckTextShadow"] == "none"
            and "repeating-linear-gradient" in guard["launcherBgImage"]
            and guard["contentHitInsideCk"]
            and guard["menuAnim"] != "none"
        )
        check("CRT guardrails: overlays off content, scanlines on chrome, frame decorative", ok, json.dumps(guard))

        # reduced motion removes flicker/animations
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(300)
        rm = page.evaluate(
            """() => {
              const menu = document.querySelector('#launcher-pane .global-menu-button');
              const any = document.querySelector('.note-tab');
              return {anim: getComputedStyle(menu).animationName, dur: getComputedStyle(menu).animationDuration,
                      tabDur: getComputedStyle(any).transitionDuration};
            }"""
        )
        check("CRT reduced-motion disables brand flicker/animations", rm["anim"] == "none", json.dumps(rm))
        page.emulate_media(reduced_motion="no-preference")

        # 4. Print / PDF from dark CRT
        page.emulate_media(media="print")
        page.wait_for_timeout(500)
        pr = page.evaluate(
            """() => {
              const split = document.querySelector('.note-split.visible');
              const ck = document.querySelector('.note-split.visible .ck-content');
              const pre = ck.querySelector('pre');
              const before = getComputedStyle(split, '::before');
              const after = getComputedStyle(split, '::after');
              return {bodyBg: getComputedStyle(document.body).backgroundColor,
                      ckColor: getComputedStyle(ck).color,
                      preBg: pre ? getComputedStyle(pre).backgroundColor : null,
                      beforeDisplay: before.display, afterDisplay: after.display,
                      shadow: getComputedStyle(split).boxShadow};
            }"""
        )
        ok = (
            pr["bodyBg"] == "rgb(255, 255, 255)"
            and pr["ckColor"] == "rgb(21, 23, 24)"
            and pr["preBg"] == "rgb(245, 245, 242)"
            and pr["beforeDisplay"] == "none"
            and pr["afterDisplay"] == "none"
            and pr["shadow"] == "none"
        )
        check("print from dark CRT is white paper, no brackets/shadows", ok, json.dumps(pr))
        page.emulate_media(media="screen")

        # 5. Font fallback when the provider note is unavailable
        ctx2 = browser.new_context(viewport={"width": 1440, "height": 900}, storage_state=AUTH)
        page2 = ctx2.new_page()
        page2.route("**/custom/fonts/lain-mono.woff2", lambda route: route.abort())
        page2.goto(BASE + "/", wait_until="networkidle", timeout=60000)
        page2.wait_for_timeout(1500)
        put_options(page2, {"theme": "lain-wired-balanced"})
        page2.goto(f"{BASE}/#root/{FIXTURE}", wait_until="networkidle", timeout=60000)
        page2.reload(wait_until="domcontentloaded", timeout=60000)
        page2.wait_for_timeout(2500)
        fb = page2.evaluate(
            """() => {
              const sb = document.querySelector('.status-bar');
              const title = document.querySelector('.note-split.visible .note-title-widget input');
              return {loaded: document.fonts.check('12px "LAIN Mono"'),
                      statusFont: sb ? getComputedStyle(sb).fontFamily : null,
                      titleVisible: title ? title.getBoundingClientRect().width > 40 : false,
                      bg: getComputedStyle(document.body).getPropertyValue('--main-background-color').trim()};
            }"""
        )
        check(
            "missing font note: fallback stack, layout intact",
            fb["loaded"] is False and fb["titleVisible"] and fb["bg"] == "#0C1114" and "ui-monospace" in (fb["statusFont"] or ""),
            json.dumps(fb),
        )
        ctx2.close()

        # 6. Restore a sensible QA default
        put_options(page, {"theme": "lain-wired-balanced"})
        ctx.close()
        browser.close()

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\nFunctional QA: {passed}/{len(results)} checks passed.")
    (ROOT / "tests" / "qa_functional_results.json").write_text(json.dumps([{"name": n, "ok": o, "detail": d} for n, o, d in results], indent=2) + "\n")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
