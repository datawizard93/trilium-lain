#!/usr/bin/env python3
"""Verify every LAIN Icons glyph renders with the installed pack in live Trilium 0.109.1."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
manifest = json.loads((ROOT / "dist" / "icon-pack" / "manifest.json").read_text(encoding="utf-8"))["icons"]
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, storage_state=str(ROOT / "tests" / "auth.json"))
    page = ctx.new_page()
    page.goto("http://127.0.0.1:8080/", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2200)
    res = page.evaluate(
        """async (keys) => {
          const box = document.createElement('div');
          box.id = 'ln-all';
          box.style.cssText = 'position:fixed;left:-9999px;top:0;display:flex;flex-wrap:wrap;';
          for (const key of keys) {
            const i = document.createElement('i');
            i.className = 'ln ' + key;
            i.style.cssText = 'font-size:32px;line-height:1;width:32px;height:32px;';
            box.append(i);
          }
          document.body.append(box);
          try { await document.fonts.load('32px "trilium-icon-pack-ln"'); } catch (e) {}
          await document.fonts.ready;
          const items = Array.from(box.querySelectorAll('i'));
          const rows = items.map((el) => {
            const before = getComputedStyle(el, '::before');
            const r = el.getBoundingClientRect();
            return { cls: el.className, content: before.content, font: getComputedStyle(el).fontFamily,
                     w: Math.round(r.width), h: Math.round(r.height) };
          });
          box.remove();
          return { loaded: document.fonts.check('32px "trilium-icon-pack-ln"'), rows };
        }""",
        list(manifest.keys()),
    )
    bad = [r for r in res["rows"] if not r["content"] or r["content"] in ('""', "none") or r["font"] != "trilium-icon-pack-ln" or r["w"] != 32 or r["h"] != 32]
    result = {"icons": len(manifest), "checked": len(res["rows"]), "fontLoaded": res["loaded"], "failures": bad[:10], "failureCount": len(bad)}
    (ROOT / "tests" / "qa_icons_results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    ctx.close(); b.close()
    raise SystemExit(0 if not bad and res["loaded"] else 1)
