# QA report — LAIN v1.0.0

**Test date:** 2026-12-31
**Target:** Trilium 0.109.1 (Linux x64 server UI, `theme-next-light.css` /
`theme-next-dark.css` built 2026-12-31)
**Browser:** Playwright Chromium headless shell 161.0.8219.4
**Test vault:** disposable local Trilium 0.109.1 server (not shipped; created
under `tests/trilium/` during QA) with demo notes plus LAIN theme notes, a
custom rich-text fixture and a custom code fixture.

Automated artifacts live next to this report:

- `tests/contrast_report.txt` — WCAG pair audit (96 pairs).
- `tests/verify_dist_report.txt` — CSS parser, token, label, font and icon
  archive checks.
- `tests/qa_functional_results.json` / `tests/qa_functional_output.txt` —
  23 live functional checks.
- `tests/qa_icons_results.json` — all 96 icon glyphs measured in the browser.
- `docs/screenshots/` — 14 curated captures from the live 109.1 instance.

## Summary

| Area | Result |
|---|---|
| WCAG contrast audit (text, UI boundaries, focus, syntax) | **96 / 96 pairs pass** |
| Distribution structure / parse / licenses / tokens | **All checks pass** |
| Functional checks (six themes, persistence, Auto OS follow, live switch, CRT guardrails, reduced motion, print, font fallback) | **23 / 23 pass** |
| Icon pack rendering (subset font, manifest, live CSS, browser) | **96 / 96 icons render** |
| Import bundle ZIP | **Import verified** (parent, font note + label, six theme notes + labels restored) |
| Icon pack ZIP | **Import verified** (JSON code note, `#iconPack=ln`, WOFF2 attachment, 96 generated CSS classes) |
| Visual review | Desktop vertical, desktop horizontal, mobile, empty states, menus, options, collections, code note, rich text — all reviewed |

## Environment details

- Trilium 0.109.1 official Linux x64 server tarball, bundled Node v24.24.0,
  port 8080, fresh data directory, demo content initialised.
- Installed into the test vault with `tests/install_to_instance.py` (ETAPI):
  **LAIN Mono** file note with `#customResourceProvider=fonts/lain-mono.woff2`
  and six CSS code notes with the documented `appTheme` / `appThemeBase`
  labels.
- Fixtures: **LAIN Fixture — Text** (headings, paragraphs, inline code, link,
  reference link, user colour, highlight, quote, note/warning admonitions,
  lists, table, rule, embedded code block) and **LAIN Fixture — Code**
  (JavaScript code note).
- The custom resource font route returned `200 application/octet-stream`
  with the 22,496-byte WOFF2.

## 1. Contrast — 96/96 pass

`scripts/check_contrast.py` checks 48 pairs per mode against `src/tokens.py`.
Semi-transparent hover tints are composited over the mode's editor ground.
Pairs include:

- primary, strong, muted and faint text across editor/tree/launcher/raised/
  menu/hover/active/selected/input surfaces;
- red, teal, amber, blue, violet and green signals on their intended grounds;
- labels on red/teal fills;
- selection, find and current-find highlight pairs;
- control borders and focus rings at 3:1 against editor, input and raised
  surfaces;
- all 13 syntax tokens at 4.5:1 against `--lain-bg-code`.

Selected measured ratios (Real World / Wired):

| Pair | Ratio |
|---|---|
| Body text / editor | 14.53 / 14.47 |
| Muted text / editor | 6.46 / 6.53 |
| Signal red / editor | 5.78 / 6.31 |
| Teal / editor | 5.62 / 11.67 |
| Label on red fill | 6.26 / 6.40 |
| Label on teal fill | 6.35 / 11.85 |
| Control border / editor | 3.75 / 4.01 |
| Syntax comment / code surface | 4.62 / 5.59 |
| Syntax keyword / code surface | 6.02 / 9.15 |

(Exact full output is in `tests/contrast_report.txt`.)

## 2. Distribution checks

`scripts/verify_dist.py` (run with `.venv/bin/python`):

- six theme files generated; IDs and note-title headers consistent; all
  `appTheme` / `appThemeBase` values correct;
- no `@import`, no `http(s)` URLs, no `appCss` label outside comments;
- standalone font URL is `"/custom/fonts/lain-mono.woff2"`;
- tinycss2 parses every stylesheet with zero qualified-rule, at-rule or
  declaration errors;
- every referenced `--lain-*` token is defined; all required tokens exist in
  each mode; Auto files contain `--theme-style-auto: true`,
  `prefers-color-scheme: dark`, and both token sets;
- Balanced files contain no `lain-flicker`/`lain-ghost-shift` rules; CRT files
  contain both keyframes plus reduced-motion and contrast guards;
- output sizes (unminified): 98,678 / 98,653 bytes Balanced,
  110,882 / 110,857 bytes CRT, 101,964 / 114,168 bytes Auto — all under the
  120 KB budget;
- bundled font is byte-identical to pinned Departure Mono 1.500 and starts with
  `wOF2`; OFL and MIT license texts present;
- icon pack manifest has 96 valid `ln-…` keys with non-empty glyph + terms,
  all 96 codepoints exist in the subset WOFF2, and `LAIN-Icons.zip` contains
  exactly `!!!meta.json`, `LAIN Icons.json`, `LAIN Icons_lain-icons.woff2`;
  metadata declares a JSON code note, `#iconPack=ln` and the `font/woff2`
  attachment.

## 3. Functional checks — 23/23 pass

`tests/qa_functional.py` runs against the live 109.1 instance:

1. **All six themes install and apply** with the expected `data-theme-id`,
   body scheme class, `--main-background-color`, `--theme-style`, base
   stylesheet (`theme-next-light.css` / `theme-next-dark.css` / both for Auto)
   and loaded LAIN Mono font.
2. **Persistence:** every theme survives a reload.
3. **Auto themes:**
   - light default when OS is light, `--theme-style-auto: true`;
   - flip OS `prefers-color-scheme` light → dark **without reload**: token
     ground changes `#F3F1EA → #0C1114`, `--theme-style` changes to `dark`,
     body gets `dark-theme` and the base dark stylesheet activates;
   - flip back dark → light live;
   - persisted after reload in dark.
4. **No console errors or failed requests** during the theme passes.
5. **Live UI switch:** via Global menu → Theme → *LAIN // Wired — CRT*, the
   app switched from Real World Balanced to Wired CRT without a page reload
   (`data-theme-id`, ground, scheme and stylesheet all updated live).
6. **CRT guardrails (computed styles + hit test):**
   - note frame `::before` / `::after` have `pointer-events: none`;
   - editor `.ck-content` has `background-image: none` and
     `text-shadow: none`; hit-testing the middle of the content returns an
     element inside the editor;
   - scanline `repeating-linear-gradient` is present on the launcher;
   - brand flicker animation and drop-shadow are active in CRT.
7. **Reduced motion:** under `prefers-reduced-motion: reduce`, the brand
   animation name becomes `none`, duration `0s`, and transitions collapse to
   ~0 s.
8. **Print media from dark CRT:** body computes to `rgb(255,255,255)`,
   content ink `rgb(21,23,24)`, code block ground `rgb(245,245,242)`, note
   shadow `none`, frame pseudo-elements `display: none`.
9. **Missing font note simulation:** aborting the font request yields
   `document.fonts.check('12px "LAIN Mono"') === false`, while the status bar
   computes the full fallback stack (`"LAIN Mono", ui-monospace, "Cascadia
   Mono", "Roboto Mono", monospace`), the title remains laid out and the
   theme colours still apply.

## 4. Icon pack verification

- `scripts/build_icons.py`: 96 selected Tabler 3.65.0 outline glyphs, 96
  codepoints preserved, subset font 15,356 bytes (97 glyphs incl. `.notdef`);
  builder verifies every requested codepoint survived subsetting.
- `tests/qa_icons.py`: in live Trilium with the pack installed, all 96
  `ln ln-<key>` elements resolve to `font-family: trilium-icon-pack-ln`, have
  non-empty `::before` glyph content, loaded font status `true`, and render at
  32×32 px with 0 failures.
- **ZIP import test:** after removing the manual pack note, importing
  `dist/icon-pack/LAIN-Icons.zip` through the real
  `POST /api/notes/:parent/notes-import` endpoint with `safeImport=false`
  created a JSON code note **LAIN Icons** with `#iconPack=ln` and a
  `font/woff2` attachment (15,356 bytes). `/api/icon-packs.css` then contained
  96 `.ln-…` rules; the pack appeared as the second pack in the live icon
  picker (*“Search 1731 icons across 2 packs”*; Boxicons 1635 + LAIN 96).
- **Bundle import test:** importing
  `dist/releases/lain-trilium-theme-1.0.0-trilium-import.zip` with
  `safeImport=false` created a **LAIN Theme** text note containing
  **LAIN Mono** (`file/application/octet-stream`,
  `customResourceProvider=fonts/lain-mono.woff2`) and the six CSS code notes
  with the exact `appTheme` / `appThemeBase` labels. Temporary QA notes were
  deleted afterwards.

## 5. Visual review matrix

Captured from live Trilium 0.109.1 in `docs/screenshots/`:

| # | File | What it covers |
|---|---|---|
| 01 | `01-real-world-balanced-text.png` | Real World Balanced: rich text, tree, tabs, alerts, TOC |
| 02 | `02-wired-balanced-text.png` | Wired Balanced: same fixture in dark |
| 03 | `03-real-world-crt-text.png` | Real World CRT: scanlines, bezel, brackets, glow |
| 04 | `04-wired-crt-text.png` | Wired CRT: dark CRT frame, brackets, glow |
| 05 | `05-real-world-crt-empty.png` | Light CRT empty state: readout, grid, `現実` ghost |
| 06 | `06-wired-crt-empty.png` | Dark CRT empty state: readout, scanlines, `ワイヤード` ghost |
| 07 | `07-wired-balanced-code.png` | Code note with LAIN syntax palette and mono gutter |
| 08 | `08-wired-calendar.png` | Calendar collection (FullCalendar palette bridge) |
| 09 | `09-wired-options.png` | Options dialog / Appearance page |
| 10 | `10-theme-menu.png` | Global menu + Theme submenu listing all six LAIN entries |
| 11 | `11-auto-balanced-dark.png` | Auto Balanced switched to dark by emulated OS |
| 12 | `12-wired-balanced-horizontal.png` | Horizontal launcher layout |
| 13 | `13-wired-balanced-mobile.png` | Mobile 390×844 layout |
| 14 | `14-lain-font-and-icons.png` | Departure Mono specimen + 12 optional icon samples |

Also manually reviewed in the live session: right-pane filter field, icon
picker popup (dark-tiered field, square cards, filter layout), settings modal,
global menu rows/shortcuts, top toolbar with many tabs, code block language
badge, search/replace styling hooks and the options modal in Wired Balanced.

Additional checks during screenshot generation and exploration:

- FullCalendar (`Journal`) renders the today marker in red, weekday headers in
  mono uppercase, and opaque, ruled cells in dark mode; its palette reads the
  same semantic tokens, so the light modes follow the Real World palette.
- Horizontal layout: two-row rail with red register line under the launcher
  row, tree on the left, tabs top, options/filter fields intact.
- Mobile layout: red rail at top and above bottom bar, no horizontal overflow
  at 390 px, readable fixture content, title row icon + title.

## 6. Known limitations / untested scope

- **Trilium version sensitivity:** the Next theme variables are marked beta
  upstream. Verified on 0.109.1 only. Future versions may rename generated
  CodeMirror token classes (`ͼ…`) or component selectors; keep
  `50-code.css`'s compat block, `15-ck-bridge.css` and `60-special.css` in
  mind when upgrading.
- **Desktop Electron shell:** tested the server UI in Chromium, which uses the
  same renderer and stylesheets. Native title-bar rendering, macOS/Windows
  window buttons and Mica/vibrancy were not visually tested on those OSes;
  background effects are explicitly disabled via CSS capability variables.
- **Trilium's dedicated print/print-to-PDF view** is a separate presentation
  path and was not scripted. The test verified direct `@media print` from the
  live dark CRT app (white ground, dark ink, light code block, no frame
  pseudo-elements or shadows). A raw headless `page.pdf()` of the app window
  still contains app chrome because Trilium does not hide its shell in
  `@media print`; it is not evidence of the app's own Print Note output and is
  not shipped in `docs/screenshots/`.
- **Not themed by design:** slide/presentation frames, PDF.js viewer canvas,
  share pages, setup and pre-login screens.
- **Auto themes** follow the OS; Trilium's options page states that colour
  scheme overrides are unavailable for custom themes. Use one of the four
  fixed themes for manual light/dark control.
- **Icon glyphs** are MIT Tabler artwork curated into a pack; not original
  drawings. The pack's private-use codepoints rely on the bundled WOFF2
  attachment (do not swap in a differently built icon font without updating
  the manifest).
- **Contrast:** ratios cover token pairs; arbitrary user-picked note colours
  are constrained by Trilium's LCH adaptive-colour rules, re-tuned in
  `15-ck-bridge.css`, not by the token audit.

## 7. Reproducing QA

With a disposable Trilium 0.109.1 instance on `http://127.0.0.1:8080`
(demo content initialised), create `tests/etapi_token.txt` from an ETAPI token
or `POST /etapi/auth/login`, and save a logged-in Playwright storage state as
`tests/auth.json`. Install the dev requirements first
(`python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt &&
.venv/bin/python -m playwright install chromium`). Then:

```bash
python3 scripts/build.py && python3 scripts/build_icons.py
python3 scripts/check_contrast.py
.venv/bin/python scripts/verify_dist.py
python3 tests/install_to_instance.py --with-icons
python3 tests/create_fixtures.py
.venv/bin/python tests/qa_functional.py
.venv/bin/python tests/qa_icons.py
.venv/bin/python tests/make_screenshots.py
.venv/bin/python tests/make_import_bundle.py
.venv/bin/python scripts/package_release.py
```

The QA scripts rely on the demo notes (the Journal note ID `BG7s0IhJpiG0` is
used for the calendar capture) and on the fixture IDs written to
`tests/installed_notes.json` by `install_to_instance.py` /
`create_fixtures.py`. Test credentials, cookies, the disposable server and the
virtual environment are not part of the release archive.
