# QA report — LAIN v1.2.0

**Test date:** 2026-12-31
**Target:** Trilium 0.109.1 (Linux x64 server UI, `theme-next-light.css` /
`theme-next-dark.css` built 2026-12-31)
**Browser:** Playwright Chromium headless shell 161.0.8219.4
**Test vault:** disposable local Trilium 0.109.1 server (not shipped; created
under `tests/trilium/` during QA) with demo notes plus LAIN theme notes, a
custom rich-text fixture and a custom code fixture.

Automated artifacts live next to this report:

- `tests/contrast_report.txt` — WCAG pair audit (384 pairs across four accents).
- `tests/verify_dist_report.txt` — CSS parser, token, label, font and icon
  archive checks.
- `tests/qa_functional_results.json` / `tests/qa_functional_output.txt` —
  71 live functional checks.
- `tests/qa_motifs_results.json` / `tests/qa_motifs_output.txt` — 15 live
  motif checks (Wired pane grid, tree wires, terminal windows, zen title,
  options-dialog close, accent retint, CRT motion).
- `tests/qa_icons_results.json` — all 96 icon glyphs measured in the browser.
- `docs/screenshots/v1.2.0/` — 19 curated captures from the live 109.1 instance.

## Summary

| Area | Result |
|---|---|
| WCAG contrast audit (text, UI boundaries, focus, syntax across all four accents) | **384 / 384 pairs pass** |
| Distribution structure / parse / licenses / tokens | **All checks pass** |
| Functional checks (24 themes/accent variants, persistence, Auto OS follow, live switch, CRT guardrails, reduced motion, print, font fallback) | **71 / 71 pass** |
| Motif checks (Wired CRT pane grid, tree wires, terminal titlebars/LEDs, options-dialog close, zen title header, accent retint, hover/tree motion, reduced-motion and print guards) | **15 / 15 pass** |
| Icon pack rendering (subset font, manifest, live CSS, browser) | **96 / 96 icons render** |
| Import bundle ZIP | **Export + import verified** (parent, font note + label, 24 accent theme notes + labels) |
| Icon pack ZIP | **Import verified** (JSON code note, `#iconPack=ln`, WOFF2 attachment, 96 generated CSS classes) |
| Visual review | Desktop vertical, desktop horizontal, mobile, empty states, menus, options, collections, code note, rich text, Green/Amber/Violet accents — all reviewed |

## Environment details

- Trilium 0.109.1 official Linux x64 server tarball, bundled Node v24.24.0,
  port 8080, fresh data directory, demo content initialised.
- Installed into the test vault with `tests/install_to_instance.py` (ETAPI):
  **LAIN Mono** file note with `#customResourceProvider=fonts/lain-mono.woff2`
  and 24 CSS code notes (six structural variants × Teal/Green/Amber/Violet)
  with the documented `appTheme` / `appThemeBase` labels.
- Fixtures live under a separate **LAIN Fixtures** root note so screenshot
  captures keep the **LAIN Theme** branch collapsed.
- Fixtures: **LAIN Fixture — Text** (headings, paragraphs, inline code, link,
  reference link, user colour, highlight, quote, note/warning admonitions,
  lists, table, rule, embedded code block) and **LAIN Fixture — Code**
  (JavaScript code note).
- The custom resource font route returned `200 application/octet-stream`
  with the 22,496-byte WOFF2.

## 1. Contrast — 384/384 pass

`scripts/check_contrast.py` checks 48 pairs per mode per accent against
`src/tokens.py` (48 × 2 modes × 4 accents = 384). Semi-transparent hover
tints are composited over the mode's editor ground. Pairs include:

- primary, strong, muted and faint text across editor/tree/launcher/raised/
  menu/hover/active/selected/input surfaces;
- red, teal, amber, blue, violet and green signals on their intended grounds;
- labels on red and accent fills;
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
| Teal accent / editor | 5.62 / 11.67 |
| Label on red fill | 6.26 / 6.40 |
| Label on teal fill | 6.35 / 11.85 |
| Control border / editor | 3.75 / 4.01 |
| Syntax comment / code surface | 4.62 / 5.59 |
| Syntax keyword / code surface | 6.02 / 9.15 |

(Selected Teal baseline ratios shown; Green, Amber and Violet accent pairs all
pass too. Exact full output is in `tests/contrast_report.txt`.)

## 2. Distribution checks

`scripts/verify_dist.py` (run with `.venv/bin/python`):

- 24 theme files generated; IDs, titles, accents and note-title headers
  consistent; all `appTheme` / `appThemeBase` values correct;
- no `@import`, no `http(s)` URLs, no `appCss` label outside comments;
- standalone font URL is `"/custom/fonts/lain-mono.woff2"`;
- tinycss2 parses every stylesheet with zero qualified-rule, at-rule or
  declaration errors;
- every referenced `--lain-*` token is defined; all required tokens exist in
  each mode and accent; Auto files contain `--theme-style-auto: true`,
  `prefers-color-scheme: dark`, and both accent-matched token sets;
- Balanced files contain no `@keyframes lain-*` rules; CRT files contain all
  five keyframes (`lain-flicker`, `lain-ghost-shift`, `lain-window-boot`,
  `lain-hover-glitch`, `lain-wire-pulse`) plus reduced-motion and contrast
  guards;
- output sizes (unminified): 105,635–127,057 bytes across the 24 themes
  (Balanced ~105.6–109.0 KB, CRT ~123.7–127.1 KB) — all under the 132 KB
  budget (raised from 120 KB for v1.1.0 motifs);
- bundled font is byte-identical to pinned Departure Mono 1.500 and starts with
  `wOF2`; OFL and MIT license texts present;
- icon pack manifest has 96 valid `ln-…` keys with non-empty glyph + terms,
  all 96 codepoints exist in the subset WOFF2, and `LAIN-Icons.zip` contains
  exactly `!!!meta.json`, `LAIN Icons.json`, `LAIN Icons_lain-icons.woff2`;
  metadata declares a JSON code note, `#iconPack=ln` and the `font/woff2`
  attachment.

## 3. Functional checks — 71/71 pass

`tests/qa_functional.py` runs against the live 109.1 instance:

1. **All 24 themes/accent variants install and apply** with the expected
   `data-theme-id`, body scheme class, `--main-background-color`,
   `--theme-style`, accent `--lain-teal` value, base stylesheet
   (`theme-next-light.css` / `theme-next-dark.css` / both for Auto) and loaded
   LAIN Mono font.
2. **Persistence:** every theme/accent survives a reload with the same accent
   token.
3. **Auto themes (all four accents):**
   - light default when OS is light, `--theme-style-auto: true` and the Real
     World accent token;
   - flip OS `prefers-color-scheme` light → dark **without reload**: token
     ground changes `#F3F1EA → #0C1114`, the accent token switches from its
     Real World to Wired value, `--theme-style` changes to `dark`, body gets
     `dark-theme` and the base dark stylesheet activates;
   - flip back dark → light live;
   - persisted after reload in dark with the Wired accent token.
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

## 3b. Motif checks — 15/15 pass

`tests/qa_motifs.py` runs against the live 109.1 instance:

1. **Wired CRT dark pane grid:** left and right panes compute five background
   layers (scanlines + 32 px/128 px teal drafting grids) while `.ck-content`
   stays `background-image: none`.
2. **Tree wires:** nested rows carry `li::before`/`li::after` trunk/tap
   pseudo-elements, root rows do not, every tick aligns within 1 px of its row
   centre, the trunk terminates at the last *visible* sibling (skipping the
   hidden sibling), and the active row's wire pulses with a phosphor
   `drop-shadow` in CRT.
3. **Tree wire hover:** hovering a tree row triggers the one-shot
   `lain-wire-pulse` on its tap.
4. **Slash-command popup:** typing `/` opens `.slash-command-menu` with a
   24 px `LAIN://COMMAND` title strip (mono lowercase label, LED backgrounds
   and CRT glow/hover animation).
5. **Quick-search popup:** `.quick-search-menu` has a 24 px
   `LAIN://QUICK SEARCH` strip, zero outer padding and the CRT glow/flicker.
6. **Options dialog regression:** the settings dialog keeps its stock
   button-only header (transparent, no LED pseudo-element, 22×22 close button
   topmost at its centre) and clicking the close button dismisses the modal.
7. **Standard dialog terminal header:** an About dialog header draws the
   6 px red LED plus amber/teal box-shadows on a dark header with the flicker
   animation.
8. **Zen title regression:** entering zen on a big-title note leaves
   `.title-row.hide-title` in place, but the LAIN override restores the sticky
   title widget (`opacity: 1`, `pointer-events: auto`, editable title input
   visible with the note title); exiting zen works.
9. **Hover glitch boundary:** hovering a launcher button runs
   `lain-hover-glitch`; `.ck-content` animation remains `none`.
10. **Wired Balanced:** tree wires are present but static, pane grid is absent,
    and hover produces no animation.
11. **Auto CRT in OS dark:** body gets `dark-theme` and the five-layer Wired
    pane grid.
12. **Green accent CRT:** `lain-wired-crt-green` computes accent `#7EDB9B`,
    glow `rgba(126, 219, 155, 0.4)`, red unchanged at `#FF5D5D`, and the
    five-layer pane grid resolves to the green accent.
13. **Reduced motion:** hover and tree-wire animation durations collapse to
    `1e-06s`.
14. **Print:** dark pane grid is cleared (`background-image: none`).
15. No console errors during the motif pass.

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
- **Bundle export/import:** `dist/releases/lain-trilium-theme-1.2.0-trilium-import.zip`
  contains the **LAIN Theme** parent, **LAIN Mono** (`file/application/octet-stream`,
  `customResourceProvider=fonts/lain-mono.woff2`) and all 24 CSS code notes
  with exact `appTheme` / `appThemeBase` labels. Every CSS payload is
  byte-identical to `dist/themes/`, and a live import through
  `POST /api/notes/:parent/notes-import` with `safeImport=false` returned
  HTTP 200. Temporary QA notes were deleted afterwards.

## 5. Visual review matrix

Captured from live Trilium 0.109.1 in `docs/screenshots/v1.2.0/`:

| # | File | What it covers |
|---|---|---|
| 01 | `01-real-world-balanced-text.png` | Real World Balanced: rich text, tree + directory wires, tabs, alerts, TOC |
| 02 | `02-wired-balanced-text.png` | Wired Balanced: same fixture in dark, static teal tree wires |
| 03 | `03-real-world-crt-text.png` | Real World CRT: scanlines, bezel, brackets, glow, live tree wire |
| 04 | `04-wired-crt-text.png` | Wired CRT: dark CRT frame, brackets, glow, Wired pane grid + live tree wire |
| 05 | `05-real-world-crt-empty.png` | Light CRT empty state: readout, grid, `現実` ghost |
| 06 | `06-wired-crt-empty.png` | Dark CRT empty state: readout, scanlines, pane grid, `ワイヤード` ghost |
| 07 | `07-wired-balanced-code.png` | Code note with LAIN syntax palette and mono gutter |
| 08 | `08-wired-calendar.png` | Calendar collection (FullCalendar palette bridge) |
| 09 | `09-wired-options.png` | Options dialog / Appearance page (stock button-only modal header preserved) |
| 10 | `10-theme-menu.png` | Global menu + Theme submenu listing all 24 LAIN entries across four accents |
| 11 | `11-auto-balanced-dark.png` | Auto Balanced switched to dark by emulated OS |
| 12 | `12-wired-balanced-horizontal.png` | Horizontal launcher layout |
| 13 | `13-wired-balanced-mobile.png` | Mobile 390×844 layout |
| 14 | `14-lain-font-and-icons.png` | Departure Mono specimen + 12 optional icon samples |
| 15 | `15-wired-balanced-zen.png` | Zen mode: minimal chrome with sticky title row restored |
| 16 | `16-wired-crt-command-palette.png` | Wired CRT `/` command palette with terminal title strip |
| 17 | `17-wired-crt-green.png` | Wired CRT with Green accent (glow, grid, wires, links, selection) |
| 18 | `18-wired-crt-amber.png` | Wired CRT with Amber accent |
| 19 | `19-wired-crt-violet.png` | Wired CRT with Violet accent |

Also manually reviewed in the live session: quick-search results with their
terminal title strip, standard dialog titlebar LEDs, the Options dialog's
preserved button-only header and close action, Wired CRT pane grid and tree
wires (including RTL mirroring and hidden-sibling trunk termination), hover
glitches, right-pane filter field, icon picker popup (dark-tiered field,
square cards, filter layout), settings modal, global menu rows/shortcuts, top
toolbar with many tabs, code block language badge, search/replace styling
hooks and the options modal in Wired Balanced.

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
  not shipped in `docs/screenshots/v1.2.0/`.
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
.venv/bin/python tests/qa_motifs.py
.venv/bin/python tests/qa_icons.py
.venv/bin/python tests/make_screenshots.py
.venv/bin/python tests/make_import_bundle.py
.venv/bin/python scripts/package_release.py
```

The QA scripts rely on the demo notes (the calendar capture locates the
Journal note via `note.title="Journal" #calendarRoot`) and on the fixture IDs
written to `tests/installed_notes.json` by `install_to_instance.py` /
`create_fixtures.py`. `make_screenshots.py` also verifies that the optional
LAIN icon pack is installed and rendering before capturing the specimen.
Test credentials, cookies, the disposable server and the virtual environment
are not part of the release archive.
