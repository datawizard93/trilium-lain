#!/usr/bin/env python3
"""Capture a full-page screenshot of a note with a given theme in the local test Trilium."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


def set_theme(page, theme: str):
    res = page.evaluate(
        """async (theme) => {
          const res = await fetch(window.glob.baseApiUrl + 'options', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json', 'x-csrf-token': window.glob.csrfToken },
            body: JSON.stringify({ theme })
          });
          return { status: res.status, text: await res.text() };
        }""",
        theme,
    )
    if res["status"] not in (200, 204):
        raise RuntimeError(f"Could not set theme {theme}: {res}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme")
    ap.add_argument("note_id")
    ap.add_argument("output")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--scheme", default="light")
    ap.add_argument("--hash", default=None, help="override note hash, e.g. root/kZM35FHSp9c1/tdMmePhgyDzM")
    ap.add_argument("--wait", type=int, default=2500)
    ap.add_argument("--full", action="store_true", default=False)
    ap.add_argument("--clip", default=None, help="clip y offset: CSS pixels from top of page, e.g. 'top:162'")
    args = ap.parse_args()

    out = Path(args.output)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": args.width, "height": args.height},
            storage_state=str(ROOT / "tests" / "auth.json"),
            color_scheme=args.scheme,
            device_scale_factor=1,
        )
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto("http://127.0.0.1:8080/", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1200)
        set_theme(page, args.theme)
        page.reload(wait_until="networkidle", timeout=60000)
        target_hash = args.hash or f"root/{args.note_id}"
        page.goto(f"http://127.0.0.1:8080/#{target_hash}", wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(args.wait)
        info = page.evaluate(
            """() => ({
              title: document.title,
              bodyClass: document.body.className,
              theme: document.body.getAttribute('data-theme-id'),
              links: Array.from(document.querySelectorAll('link[data-theme-stylesheet]')).map(l => l.getAttribute('href')),
              vars: {
                bg: getComputedStyle(document.body).getPropertyValue('--main-background-color').trim(),
                style: getComputedStyle(document.body).getPropertyValue('--theme-style').trim(),
                font: document.fonts.check('12px "LAIN Mono"')
              }
            })"""
        )
        page.screenshot(path=str(out), full_page=args.full)
        print(json.dumps({"out": str(out), "info": info, "consoleErrors": errors[:6]}, ensure_ascii=False))
        ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
