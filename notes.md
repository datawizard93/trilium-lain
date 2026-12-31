# Builder notes — LAIN theme family

Audience: the next build agent picking this project up cold. Read this before
changing CSS, bumping Trilium support, or rebuilding releases. User-facing
documentation is in `README.md`, `INSTALL.md`, `DESIGN.md`, and `QA.md`.

## Current state

- **Version:** `1.1.0` (`VERSION` in `src/tokens.py`). Base history sits on
  git commit `1c03ea8d3e434a4d28c47ba80d927fed0b94cba4` (`Initial commit v1.0.0`);
  v1.1.0 adds the Wired pane grid, tree directory wires, terminal-styled popups
  and the CRT motion set (not yet committed unless you commit the working tree).
- **Target:** Trilium **0.109.1** (marketed as Trilium, formerly TriliumNext),
  modern `next` theme engine. Not compatible with original/legacy Trilium.
- **Shipped:** six CSS themes, bundled Departure Mono 1.500 font note asset,
  optional 96-glyph LAIN Icons pack (Tabler 3.65.0 subset), docs, 14
  screenshots, import bundle, release archive.
- **Verification as of 2026-12-31:** contrast 96/96, distribution checks pass,
  live functional QA 23/23, motif QA 14/14, icon glyph QA 96/96. Evidence is
  committed under `tests/*_report.txt`, `tests/qa_functional_results.json`,
  `tests/qa_motifs_results.json`, `tests/qa_icons_results.json`, and `QA.md`.
  v1.1.0 follow-up fixes: Options dialog keeps its stock transparent
  button-only header (no LED pseudo, stock title metrics, clickable close X);
  `lain-window-boot` uses opacity only (no filter containing block); zen mode
  restores the sticky title row via CSS when `.hide-title` remains.
- **Not in the repo right now (intentionally removed after QA):** `.venv/`,
  `tests/trilium/` (disposable server + vault), `tests/trilium-src/`,
  `tests/auth.json`, `tests/etapi_token.txt`, `tests/installed_notes.json`.
  The QA scripts are all still here; recreate the rig using the recipe below
  before running them again. All of those paths are in `.gitignore`.
- The built artifacts in `dist/` **are** checked in and match the current
  source. `dist/releases/lain-trilium-theme-1.1.0.zip` is the end-user release.

## Non-negotiable design rules

These came from the user's brief and earlier planning; keep them unless the
user explicitly changes direction:

1. **Four fixed themes + two Auto themes, always.** Fixed = Real World
   light, Wired dark, each at Balanced and CRT intensity. Auto = Balanced and
   CRT, following OS colour scheme. IDs and `appThemeBase` values are stable;
   never silently rename them (see matrix below).
2. **Balanced is safe for daily use; CRT is opt-in.** CRT must add scanlines,
   glow, brackets, brand flicker, ghost-shift glitch, the Wired pane grid and
   terminal/wire motion, but **never over the reading/editing column, code,
   menus or inputs**. The Wired grid belongs to the side-pane backgrounds only
   (never `.ck-content`, `.cm-content` or menus); tree wires are structural
   chrome in both intensities and animate only in CRT. Every CRT rule lives in
   `src/styles/90-motifs-crt.css`; Balanced files must not contain it or any
   `@keyframes lain-*`.
3. **Red = active/attention/Lain; teal = links/interaction/Wired.** Red is
   limited to active bar/icon, launcher mark/register line, active tab line,
   caret, focus, errors, destructive actions and find-current. Syntax uses red
   only for errors.
4. **Notes are the screen.** Solid editor/tree/code surfaces. No glass,
   backdrop filters or gradients behind reading text. Editor/content surfaces
   are opaque; the Wired CRT drafting grid sits on the side panes and empty
   state only (never behind reading text).
5. **Font is an accent.** Departure Mono (renamed `"LAIN Mono"` in CSS) is for
   micro-labels, machine voices, status/panel headings, shortcuts, empty-state
   readouts and specimen; body/headings stay Inter or the user's font.
6. **Open assets only.** Departure Mono is OFL 1.1; icons are curated MIT
   Tabler glyphs. No official *Serial Experiments Lain* art, logos, screenshots
   or copied UI. Keep `THIRD_PARTY_NOTICES.md` and license files current.
7. **No network dependencies in CSS.** No `@import`, no remote URLs. The only
   external asset is the local custom-provider font route
   `/custom/fonts/lain-mono.woff2`; everything must still fall back cleanly if
   the font note is absent.

## Theme matrix (do not drift)

| Note title | `appTheme` ID | `appThemeBase` | Mode | Intensity |
|---|---|---|---|---|
| LAIN // Real World — Balanced | `lain-real-balanced` | `next-light` | fixed light | balanced |
| LAIN // Wired — Balanced | `lain-wired-balanced` | `next-dark` | fixed dark | balanced |
| LAIN // Real World — CRT | `lain-real-crt` | `next-light` | fixed light | CRT |
| LAIN // Wired — CRT | `lain-wired-crt` | `next-dark` | fixed dark | CRT |
| LAIN // Auto — Balanced | `lain-auto-balanced` | `next` | OS auto | balanced |
| LAIN // Auto — CRT | `lain-auto-crt` | `next` | OS auto | CRT |

Theme notes must carry only `appTheme` + `appThemeBase` (never `appCss`).

## Repo map

```text
src/tokens.py                 SOURCE OF TRUTH: REAL/WIRED token dicts, THEMES matrix, CONTRAST_PAIRS, VERSION
src/styles/
  00-font.css                 @font-face for "LAIN Mono" → /custom/fonts/lain-mono.woff2
  10-base.css                 tokens block injection point + ~320 Next variable mappings + root bgfx disable + selection/caret
  15-ck-bridge.css            CKEditor variables + adaptive colour limits restated on #trilium-app
  20-chrome.css               launcher, tree, tabs, panes, title, right pane, status bar, mobile chrome
  30-controls.css             buttons, inputs, selects, menus, modals, toasts, tooltips, options, scrollbars
    NOTE: controls loads BEFORE chrome in build.py so chrome's field overrides win.
  40-content.css              CKEditor text, links, quotes, admonitions, code blocks, tables, tabs, find, empty-note labels
  50-code.css                 CodeMirror editor styling + legacy cm-* palette + final 0.109 generated-class syntax override
  60-special.css              FullCalendar palette bridge, cards, collections, Excalidraw, maps
  80-motifs-balanced.css      empty-state grid, quiet identity details (both intensities include it)
  90-motifs-crt.css           ALL CRT effects + reduced-motion + prefers-contrast guards (only CRT files include it)
  95-responsive.css           mobile/tablet tweaks
  99-print.css                white-paper @media print overrides
scripts/
  build.py                    tokens + partials → dist/themes/*.css + manifest + dist/fonts copy
  build_icons.py              curated icon list + pinned Tabler metadata/webfont → manifest + subset WOFF2 + import ZIP
  check_contrast.py           stdlib WCAG audit of src/tokens.py (96 pairs)
  verify_dist.py              tinycss2 parse, token/label/header checks, sizes, font hash, icon cmap + ZIP structure
  package_release.py          stages docs/dist/screenshots → dist/releases/lain-trilium-theme-<ver>.zip
vendor/                       pinned dev-only inputs (NOT in release): Departure Mono, Tabler 3.65 metadata + outline webfont, 0.109.1 reference CSS
icon-pack/icons.json          curated 96-icon selection with source name, display name, aliases
dist/themes/                  generated six CSS + manifest.json (checked in)
dist/fonts/                   lain-mono.woff2 (unmodified Departure Mono v1.500) + OFL
dist/icon-pack/               manifest.json, lain-icons.woff2, LAIN-Icons.zip, icons.json, !!!meta.json, Tabler MIT
dist/releases/                <ver>-trilium-import.zip (one-step bundle) + <ver>.zip (full release)
docs/screenshots/             14 curated live captures (01–14; 14 rendered after 09 in script but named by content)
tests/                        QA scripts + evidence reports (no server/venv committed); includes qa_motifs.py
```

`docs/screenshots/14-lain-font-and-icons.png` is generated by
`tests/make_screenshots.py` via an injected overlay; the other 13 are real app
states. `tests/capture.py` is a small ad-hoc single-shot helper from
exploration; the maintained generator is `make_screenshots.py`.

## Build pipeline and commands

System `python3` (3.12 here) can run `build.py`, `build_icons.py` (fontTools is
installed system-wide), `check_contrast.py`, and `package_release.py`.
`verify_dist.py` needs `tinycss2` (+ `fonttools`+`brotli` for icon cmap) and the
live QA scripts need Playwright, so use a venv:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium
```

| Command | What it does |
|---|---|
| `python3 scripts/build.py` | Emits six standalone CSS files + `dist/themes/manifest.json`; copies font/OFL to `dist/fonts/`; **deletes stale `dist/themes/*.css`**. |
| `python3 scripts/build_icons.py` | Validates all 96 sources against `vendor/tabler-icons/icons.json`; subsets `vendor/tabler-webfont/dist/fonts/tabler-icons-outline.woff2`; writes manifest, subset, `!!!meta.json`, `LAIN-Icons.zip`. |
| `python3 scripts/check_contrast.py` | Composites translucent backgrounds over `--lain-bg`; fails if any `CONTRAST_PAIRS` entry misses its threshold. |
| `.venv/bin/python scripts/verify_dist.py` | Fails on parse errors, undefined tokens, wrong labels/base, missing guards, remote URLs, any `@keyframes lain-*` in Balanced, missing new CRT keyframes, >132 KB, missing tokens, bad icon cmap/ZIP. |
| `.venv/bin/python scripts/package_release.py` | Requires docs, screenshots, theme builds, icons, import bundle; stages and zips; prints file count/size. |
| `python3 tests/install_to_instance.py [--with-icons]` | ETAPI helper for local test instance; reads `tests/etapi_token.txt`, writes `tests/installed_notes.json`. |
| `python3 tests/create_fixtures.py` | Recreates rich-text + code fixtures under installed parent; rewrites fixture IDs in `installed_notes.json`. |
| `.venv/bin/python tests/qa_functional.py` | Live checks (23 at v1.1.0); writes `qa_functional_results.json`. Needs running instance, `auth.json`, fixture IDs. |
| `.venv/bin/python tests/qa_motifs.py` | Live checks (14 at v1.1.0) for the Wired pane grid, tree wires, terminal titlebars/LEDs, Options-dialog close, zen title header and CRT motion guards; writes `qa_motifs_results.json`. |
| `.venv/bin/python tests/qa_icons.py` | Verifies all 96 `ln ln-*` glyphs against live `/api/icon-packs.css`. |
| `.venv/bin/python tests/make_screenshots.py` | Regenerates all 14 screenshots into `docs/screenshots/`; resets instance options to wired-balanced/vertical at end (does not save auth). |
| `.venv/bin/python tests/make_import_bundle.py` | Creates a temporary clean "LAIN Theme" parent in test vault, exports through Trilium UI API, writes `dist/releases/lain-trilium-theme-1.1.0-trilium-import.zip`, deletes temp parent. |

### How generation works

- `build.py` inserts a header comment (install steps + labels), `00-font.css`,
  then a generated `#trilium-app { --lain-*: … }` token block, then the partials.
  The header references `FONT_ROUTE` and `theme["base"]`; labels in comments are
  checked by `verify_dist.py`.
- **Partial order is duplicated in three constants** in `build.py`
  (`STYLE_ORDER`, `STYLE_ORDER_CRT`, `STYLE_ORDER_BALANCED`). Only the
  CRT/BALANCED lists are actually consumed today; if you add/remove a partial,
  update both consumed lists (or refactor to one list + intensity flag).
- Important order: `30-controls.css` **before** `20-chrome.css`.
  Generic field rules in controls must be overridable by later chrome rules
  (quick-search input, borderless note title). Swapping them back causes the
  note title input to show a permanent border and quick-search styling to
  fight.
- **Auto themes:** token block for Real World with `--theme-style-auto: true`,
  then a `@media (prefers-color-scheme: dark)` block containing the Wired token
  block (indented as nested CSS). All shared rules must use `--lain-*` tokens
  only. If you add mode-specific rules outside token values, Auto will not
  switch correctly unless you wrap them in the same media query (none exist
  today by design).
- `--theme-style: var(--lain-color-scheme)` is mapped in `10-base.css`.
  `getThemeStyle()` reads computed style from `body#trilium-app`; body ID is
  `trilium-app` in this app. `#trilium-app` gets `color-scheme` too.
- **Background effects:** JS `updateThemeCapabilities()` reads
  `--allow-background-effects` from `documentElement`, not body. The rule
  `:root:has(#trilium-app) { --allow-background-effects: false; }` in
  `10-base.css` is deliberate. If you "simplify" it to `#trilium-app`, the
  class `theme-supports-background-effects` reappears and hints at broken
  intent even though body isn't using `.background-effects` by default.
- Custom theme CSS is loaded **before** Next base stylesheets. Everything is
  scoped to `#trilium-app`/`body#trilium-app` so ID specificity wins. Use
  `!important` only where base itself uses it or where inline styles demand
  it; documented exceptions: tab active wrapper, blockquote border, prose
  `!important` hacks in print, FullCalendar/adaptive bridges.

### Root-composed variables (common source of bugs)

Two upstream stylesheets compute their values at `:root` before the body theme
exists. Leaving them alone means those components silently use Trilium's
default palette:

- **CKEditor** (`ckeditor-theme.css`): restated in `15-ck-bridge.css` under
  `#trilium-app` (`--ck-color-*`, adaptive LCH limits, etc.).
- **FullCalendar "Forma"** (`widgets/collections/calendar/palette.css`):
  restated in `60-special.css` on `#trilium-app` (`--fc-forma-*`). This is why
  the calendar gets red today marker, teal event accents, paper/screen
  surfaces.
- If a future Trilium adds another component with a `:root` palette that
  references `--main-*`, it will need the same body-level restatement.

### CodeMirror syntax override (most brittle part)

Trilium 0.109 bundles CodeMirror 6 with `default:vs-code-light/dark` themes.
Token colours arrive as generated classes like `.ͼu`, `.ͼ23`, `.ͼ2h`
(`U+037C` + base-36-ish id), not semantic `.cm-keyword` classes. The final
section of `50-code.css` maps ~100 of those classes to `--lain-syn-*` with
`!important`, scoped to `#trilium-app .cm-editor .cm-content .ͼ…`. This applies
both to code notes and embedded code blocks. Legacy `.cm-s-default` mapping is
also present above it. The mapping is pinned to the 0.109 CodeMirror build.

When upgrading Trilium, if code colours stop matching, inspect the generated
stylesheet rules / DOM token classes and remap; do **not** assume the old class
ids survive. The mapping table at the end of `50-code.css` groups classes by
LAIN token; dumping all rules containing `ͼ` and their computed colours (see
QA recipe below) is the quickest way to rebuild it.

## Token and contrast workflow

- `REAL` and `WIRED` dicts in `src/tokens.py` must stay key-identical; the
  builder/verifier assume this. Entries may be hex, `rgba()`, plain numbers, or
  quoted strings (mode metadata values like `"REAL WORLD"` are stored already
  quoted so CSS receives a string; e.g. `wordmark: '"WIRED"'`).
- `full_tokens(mode)` adds derived `focus` + `focus-soft` (from red); don't
  duplicate them in the dicts.
- If you add a text/background token, add relevant pairs to `CONTRAST_PAIRS`
  (48 pairs per mode → 96 checks). The checker flattens translucent
  backgrounds over the mode's `bg` and composites translucent foregrounds.
  It supports hex/rgb/rgba, not `color-mix()` or `var()`. Keep tokens used in
  contrast checks as raw colour literals.
- Contrast target: 4.5:1 body/normal text + syntax; 3:1 large text, UI
  boundaries, focus ring. Decorative hairlines (e.g. `--lain-border` on paper)
  are intentionally below 3:1; interactive borders use `--lain-border-strong`.
- Known measured values are quoted in `QA.md`; if palette changes, update those
  numbers and the sizes in QA/verify evidence, or just rewrite QA after rerun.
- Selected current values (both dicts + `CONTRAST_PAIRS`):
  - Real World: bg `#F3F1EA`, pane `#E8E6DE`, deep `#DCD9CF`, elevated
    `#FBFAF6`, text `#1C2022`, muted `#4F585A`, red `#B3261E`, teal `#0D6A6E`.
  - Wired: bg `#0C1114`, pane `#11181D`, deep `#070A0C`, elevated `#172127`,
    text `#D9E3DF`, muted `#8A9B98`, red `#FF5D5D`, teal `#5FE0C0`.

## Common changes — recipes

### Change/add a colour or token

1. Edit both `REAL` and `WIRED` in `src/tokens.py`; add contrast pairs if it's
   used for text/background semantics.
2. `python3 scripts/build.py` → `python3 scripts/check_contrast.py`.
3. Map it in `10-base.css` / `15-ck-bridge.css` / `60-special.css` as needed if
   it is a new semantic role; normally only values change, not mappings.
4. Reinstall (`tests/install_to_instance.py`), run QA/screenshot regeneration,
   rebuild import bundle + release. Update QA measured ratios if changed.

### Adjust a component style

1. Pick the right partial (chrome vs controls vs content vs special).
2. Remember load order: controls → chrome → content → code → special → motifs.
3. Scope with `#trilium-app` (or `body#trilium-app` for body classes); do not
   style bare element selectors.
4. Test all four fixed themes (Balanced vs CRT selectors matter) plus Auto in
   both schemes. Auto follows token switches automatically only if you use
   tokens.
5. Rebuild, reinstall, reload `Ctrl+R`; run `qa_functional.py` and regenerate
   affected screenshots.

### Change CRT intensity / effects

- Edit `src/styles/90-motifs-crt.css` only. Effect strengths that vary by mode
  come from tokens: `glow`, `glow-strong`, `scanline`, `scanline-gap`,
  `scanline-opacity` (currently unused directly), `ghost-a`, `ghost-b`.
- Keep scanline/glow selections on chrome only (selectors currently listed at
  top of that file and in the empty-state block). Never add
  `.ck-content`, `.cm-content`, tree rows or `.dropdown-menu` to scanline
  backgrounds. Dark-only grid lives under `body#trilium-app.dark-theme
  #left-pane/#right-pane`; the reading/editor surface stays plain.
- Terminal titlebars are base styling in `30-controls.css`
  (`.dropdown-menu.slash-command-menu::before`,
  `.dropdown-menu.quick-search-menu::before`,
  `.modal:has(> .modal-title) .modal-header::before` on desktop). The Options
  dialog header and jump-to-note search header are excluded: Options is a
  floating button-only header (keep it transparent + stock title metrics so
  the close X aligns and clicks); jump-to-note has no `.modal-title`. CRT adds
  frame glow, titlebar flicker, opacity-only `lain-window-boot`, and hover
  glitches in `90-motifs-crt.css`; ordinary small dropdowns intentionally have
  no title strip.
- Zen mode: zen.css hides `.inline-title` but the IntersectionObserver in
  InlineTitle.tsx leaves `.hide-title` on the sticky title row, making it
  opacity 0. `20-chrome.css` restores the title widget/icon under
  `body#trilium-app.zen ... .title-row.hide-title` (pointer-events auto so the
  title stays editable). Keep this override when touching title styles.
- Tree directory wires are base styling in `20-chrome.css` (`li > ul > li::before`
  trunk, `::after` tap/jack, `:has(> .fancytree-node...)` brightening). They
  rely on `contain: layout` on nested tree `li`s so lines can enter the parent
  row and gutter. `:is(:last-child, :not(:has(~ li:not(...))))` stops trunks at
  the last visible sibling while skipping hidden/filtered Fancytree li nodes.
  CRT adds `drop-shadow` and `lain-wire-pulse` only.
- Motion keyframes in CRT: `lain-flicker`, `lain-ghost-shift`,
  `lain-window-boot`, `lain-hover-glitch`, `lain-wire-pulse`. Hover glitches
  are wrapped in `(hover: hover) and (pointer: fine)`. Keep all of them out of
  Balanced (`verify_dist.py` rejects any `@keyframes lain-*` in Balanced).
- Preserve `@media (prefers-reduced-motion: reduce)` and
  `@media (prefers-contrast: more)` blocks; `verify_dist.py` fails if keyframes
  names or guard blocks disappear. Add new animated selectors to both guard
  lists. Print clears the Wired pane grid in `99-print.css`.
- CRT frame uses `.note-split::after` border + `.note-split::before` corner
  brackets (z-index 600, pointer-events none, inset 4px). Print block hides
  both. `qa_functional.py` hit-tests content at its center; re-run it after
  changing z-index/inset.

### Bump version or rename a theme

- Bump `VERSION` in `src/tokens.py`, then update literal current-version
  references in `README.md`, `INSTALL.md`, `QA.md`, `DESIGN.md`, `notes.md`,
  `tests/make_import_bundle.py` docstring (grep the version string). Bundle/release filenames derive from `VERSION` in scripts
  except docs.
- Never rename existing `appTheme` IDs or `appThemeBase` values casually;
  users' selected theme option stores the ID. Renaming needs a migration note
  and keeping old IDs as aliases or accepting reselection.
- Adding an intensity or mode requires changing `THEMES`, token dicts, builder
  partial selection, docs tables, `verify_dist.py` assumptions (it expects 6
  themes, fixed header labels), screenshots, and likely QA. Check with the
  user first; the six-theme matrix is a requirement.

### Font change/update

- Pinned source: `vendor/departure-mono/DepartureMono-Regular.woff2` v1.500,
  license `vendor/departure-mono/OFL.txt`. `build.py` copies it to
  `dist/fonts/lain-mono.woff2`; `verify_dist.py` compares bytes to vendor and
  checks `wOF2` header/size.
- CSS family name is `"LAIN Mono"` (falls back `ui-monospace`,
  `"Cascadia Mono"`, `"Roboto Mono"`, monospace). URL is `/custom/fonts/lain-mono.woff2`,
  from `FONT_ROUTE` in tokens; header comments include it too.
- Trilium install uses a **file note** with label
  `#customResourceProvider=fonts/lain-mono.woff2`. It must be non-protected.
- To change route/filename update `FONT_FILE`/`FONT_ROUTE` in `src/tokens.py`,
  header text in `build.py`, `00-font.css`, `tests/install_to_instance.py`,
  INSTALL/README/QA references, and re-import-bundle. If you swap in a
  modified/other font, do not use a Reserved Font Name if the license forbids
  it; update `THIRD_PARTY_NOTICES.md`, `dist/fonts/*` license, and OFL copy.
- Note: Departure Mono has only Regular 400 and no CJK. CJK watermark glyphs
  (`現実`, `ワイヤード`) render through system CJK fallback; that is known and
  intentional.

### Icon pack change/update

- Source of truth for selection: `icon-pack/icons.json` (`prefix`, `packName`,
  `icons[{source, display, terms}]`). Source names must exist in
  `vendor/tabler-icons/icons.json` with `styles.outline.unicode`; builder fails
  if missing. Display name `terms[0]` is shown in the picker; extra terms are
  aliases.
- Build: `python3 scripts/build_icons.py`. Outputs `dist/icon-pack/`:
  `manifest.json` (`{"icons":{"ln-source": {"glyph": "<PUA char>", "terms":[...]}}}`),
  `lain-icons.woff2` (15 KB, 96 glyphs, original Tabler PUA codepoints kept),
  `icons.json` (copy), `Tabler-Icons-MIT.txt`, `!!!meta.json`, and
  `LAIN-Icons.zip`.
- **`LAIN-Icons.zip` is a Trilium note export, not a bare two-file archive.**
  Required entries are exactly `!!!meta.json`, `LAIN Icons.json`,
  `LAIN Icons_lain-icons.woff2`; meta declares note type `code`, mime
  `application/json`, label `iconPack=ln`, attachment role `file`, mime
  `font/woff2`. `verify_dist.py` checks this structure. (A bare
  manifest+font zip would import as two unrelated notes and not work as a
  pack.)
- Tabler pinned version 3.65.0. To update: replace
  `vendor/tabler-webfont/dist/fonts/tabler-icons-outline.woff2`,
  `vendor/tabler-icons/icons.json`, licenses; update `TABLER_VERSION` in
  `build_icons.py`; update selection/name list if icons changed; update
  `THIRD_PARTY_NOTICES.md`, README/INSTALL/QA/DESIGN counts ("96") and
  `src`-independent docs references. Rebuild, re-run `qa_icons.py` and real ZIP
  import test.
- Adding/renaming icons: manifest keys are `ln-<source>`; icon picker class is
  `ln ln-<source>`; keys must match `^[a-z0-9-]+$` after prefix.
- Remove old pack note before testing ZIP import in the same vault or server
  skips duplicate prefix `ln` (it logs duplicate prefix and only uses one).
- `THIRD_PARTY_NOTICES.md` says subset preserves private-use codepoints and
  names/aliases were written for LAIN. Keep that true if regenerating.

### Regenerate import bundle and release

Both require the local QA instance because the bundle is exported via
Trilium's own API (`/api/branches/{branchId}/export/subtree/html/...`).

1. Rebuild themes/icons.
2. `python3 tests/install_to_instance.py` (updates existing notes in place;
   note content updates must go as `application/octet-stream`, see gotchas).
3. `.venv/bin/python tests/make_import_bundle.py` — creates temp parent
   "LAIN Theme" under root, font note + six CSS notes, exports subtree, checks
   the resulting archive has 8 notes (parent + font + 6 themes) with labels,
   deletes temp parent. Template parent is directly under root, so branch ID is
   `root_<parentNoteId>` (not `<parent>_<parent>`).
4. `.venv/bin/python scripts/package_release.py` — stages docs + `dist/themes`,
   `dist/fonts`, `dist/icon-pack`, only the import bundle from `dist/releases`,
   and `docs/screenshots`; writes full release zip. It does **not** include
   tests, vendor, requirements, `.gitignore`, or notes.md.
5. Verify the zip listing and sizes; update `QA.md` if CSS size numbers or
   counts changed. `package_release.py` copies the import bundle from
   `dist/releases` without rebuilding it; order matters.

## Recreating the disposable QA environment from zero

The previous test rig was removed and is gitignored. Full recreation takes a
few minutes. Do all of this inside `tests/` so cleanup is easy.

1. **Create venv at project root** (or symlink/use a temp env):
   `python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m playwright install chromium`.
2. **Download and extract Trilium 0.109.1 server** (Linux x64 ~86 MB):
   ```bash
   mkdir -p tests/trilium && cd tests/trilium
   # https://github.com/TriliumNext/Trilium/releases/download/v0.109.1/TriliumNotes-Server-v0.109.1-linux-x64.tar.xz
   tar -xf trilium.tar.xz
   ```
   Start with isolated data dir (`port 8080` default; don't collide with other
   services):
   ```bash
   cd TriliumNotes-Server-0.109.1-linux-x64
   TRILIUM_DATA_DIR="$(cd .. && pwd)/data" ./trilium.sh > ../server.log 2>&1 &
   echo $! > ../server.pid
   ```
   If port 8080 is busy, change `TRILIUM_NETWORK_PORT` or stop the other
   process; QA scripts hardcode `http://127.0.0.1:8080`.
3. **Initialise via Playwright/browser** (setup state persists; if interrupted,
   reload and continue at the current step):
   - open `/` → language → Continue → New knowledge base → **With demo
     content** → set password (e.g. disposable `lain-test-pass-42`) → log in.
   - Login page button label is **“Log in”** (not “Login”); after setting the
     password it lands on login.
   - The demo content contains the Journal note ID `BG7s0IhJpiG0` used by
     `make_screenshots.py`; creating with demo content is required for that
     script. If demo IDs differ in a future version, find the Journal note ID
     via ETAPI and update `JOURNAL` in `tests/make_screenshots.py`.
4. **Save auth state & ETAPI token** (both gitignored):
   - Use Playwright to log in, then `context.storage_state(path="tests/auth.json")`.
     Ensure cookie `trilium-device` is absent or `desktop`, not `mobile`.
   - Get an ETAPI token:
     `curl -X POST http://127.0.0.1:8080/etapi/auth/login -H 'Content-Type: application/json' -d '{"password":"…"}'`
     → write `authToken` to `tests/etapi_token.txt` (no trailing newline is
     safest; scripts `.strip()` anyway).
5. **Install into test vault:**
   ```bash
   python3 tests/install_to_instance.py --with-icons
   python3 tests/create_fixtures.py
   ```
   This creates parent **LAIN Theme** (under root), font note, six theme notes,
   icon pack (code note + attachment + label), and fixtures under the parent;
   records IDs in `tests/installed_notes.json`.
6. **Run QA:**
   `.venv/bin/python tests/qa_functional.py` (expect 23/23),
   `.venv/bin/python tests/qa_motifs.py` (expect 14/14),
   `.venv/bin/python tests/qa_icons.py` (96/96),
   `.venv/bin/python tests/make_screenshots.py` (writes docs/screenshots/),
   `.venv/bin/python tests/make_import_bundle.py`.
7. **Clean up afterward:** stop server (`kill $(cat tests/trilium/server.pid)`
   or kill the exact process; don't `pkill -f` a pattern that matches your own
   shell command line), remove `tests/trilium`, `tests/trilium-src`,
   `.venv` if desired, and test credentials. Keep evidence reports.

### Test-instance gotchas (hard-won)

- **ETAPI raw content PUT** for notes/attachments only accepts
  `text/plain`, `application/json` or `application/octet-stream`. Sending
  `text/css`/`font/woff2` yields `400 UNSUPPORTED_CONTENT_TYPE`.
  `install_to_instance.py`'s `request()` converts raw `str` to bytes and sends
  `application/octet-stream` for note content. Attachment metadata MIME must
  still be `font/woff2`.
- **Internal `/api/*` writes** (options PUT, ZIP import) need cookie
  `trilium.sid` plus header `x-csrf-token: window.glob.csrfToken`. Using ETAPI
  token alone is not enough for those endpoints. Fetch the CSRF token in a
  logged-in page and reuse `context.cookies()`.
- **Options API:** `PUT api/options` with JSON body, e.g.
  `{"theme":"lain-wired-crt"}`, `{"layoutOrientation":"horizontal"}` (values
  `"vertical"`/`"horizontal"`). Response 204. Setting via raw fetch does not
  notify an already-open SPA; reload (or use the real menu). QA uses reload for
  most; the live-switch test uses the actual Global menu → Theme click.
- **Mobile mode** is stored in cookie `trilium-device=mobile` (desktop =
  `desktop`); reset it for desktop tests. Mobile viewport is 390×844; global
  menu on mobile is the bottom-right hamburger; there is no “switch to desktop”
  item in the mobile menu, so clear/set the cookie via Playwright context.
- **Tab cleanup for screenshots:** tabs persist per context/state. To get a
  clean single-tab capture, `close_all_tabs()` (click
  `.note-tab[active] .note-tab-close` until `.note-split.empty-note.visible`
  exists), navigate to the note via `/#root/<noteId>`, then close leftover
  inactive `.note-tab:not([active]) .note-tab-close` (the placeholder “New
  tab”), move mouse away (avoid lingering “Close tab” hover tooltip), wait.
  If you simply stop when one “New tab” remains, the final screenshot has an
  extra placeholder tab and hover tooltip.
- **Empty-state capture:** close every active tab until visible split has
  `.empty-note`; empty split is always present hidden too, so use
  `.note-split.empty-note.visible`.
- **Playwright QA flakiness:** don't call `page.goto(hash)` and `page.reload()`
  back-to-back while switching themes via raw options fetch; it can race and
  yield a blank body. `qa_functional.py` now uses `open_fixture()` (full goto
  `/`, wait, hash goto, wait for `.note-split.visible .ck-content`) and
  `reload_fixture()`. If a run fails oddly, first check whether the page is
  actually booted (`window.glob` undefined = blank/aborted navigation).
- **Hidden-split selectors:** `.note-icon-widget button.note-icon` and
  `.note-title-widget input` also exist in hidden splits. Scope interactions
  to `.note-split.visible` and avoid `.first` when hidden placeholders may
  match; title-row may have `hide-title`. For icon picker in exploration, use
  JS click on `.note-split.visible:not(.hide-title) button.note-icon` or the
  active visible split.
- **Theme count/duplication:** if `install_to_instance.py` silently catches a
  failed update and creates new notes, you get duplicate `appTheme` values.
  Clean duplicates via ETAPI search `#appTheme` and reset
  `installed_notes.json["themes"] = {}` before reinstalling. Current script
  logs update failures; ensure update request uses correct content type.
- **Icon picker QA:** actual picker after opening note icon menu is
  `.tn-popup.dropdown-menu.show.tn-dropdown-menu` containing
  `.icon-picker`/`.icon-list`; it reported 1731 icons across 2 packs (Boxicons
  1635 + LAIN 96). Filter button is top-right funnel button. For bulk glyph
  validation `qa_icons.py` injects all `ln ln-…` elements offscreen and checks
  computed font/pseudo-content/size; `lain-icons-render.png` style overlays are
  optional.
- **ZIP import API** for testing bundle/icon pack: multipart POST to
  `/api/notes/{parentNoteId}/notes-import` with fields
  `taskId`, `last=true`, `safeImport=false`, `shrinkImages=false`,
  `textImportedAsText=true`, `codeImportedAsCode=true`, file field name
  `upload`. Needs session cookies + CSRF. After import, wait ~2s then query
  ETAPI; watch server log for errors. For bundle-import QA, import into a temp
  parent, check children labels recursively, then delete temp parent. Duplicate
  `appTheme`/prefix entries are tolerated until reloaded; delete QA temp
  parent afterwards.
- **ZIP export API** for import bundle: `GET
  /api/branches/{branchId}/export/subtree/html/{taskId}` using cookie session
  (ETAPI's `/etapi/notes/:id/export` does not support zip). For root child,
  `branchId = root_<parentNoteId>`; for child of another note, e.g. icon pack
  under parent, `branchId = <parentNoteId>_<childNoteId>`. Exported structure
  nests child notes under the root note entry in `!!!meta.json` (the
  verification helper flattens `children`).
- **Do not** try to use `pkill -f '…main.mjs'` inside a command whose own
  command-line contains that string; it killed the cleanup shell itself once.
  Use PID files or `ps` + explicit PID.
- **PDF:** Chromium `page.pdf()` of the app window includes the full app chrome
  because Trilium's own Print Note flow is separate; don't ship that as theme
  print evidence. Direct `@media print` computed-style checks are what
  `qa_functional.py` verifies. If a future agent wants real evidence, trigger
  Trilium's Print Note path first (not yet scripted).

## Upgrade procedure (new Trilium version)

1. Pin a new disposable server version (e.g. 0.109.x maintenance or newer)
   and get its built stylesheets / source:
   - `apps/client/src/stylesheets/theme-next-light.css`,
     `theme-next-dark.css`, `theme-next/*` (shell, forms, dialogs, menus,
     notes).
   - `apps/client/src/stylesheets/ckeditor-theme.css` (or built
     `public/stylesheets/ckeditor-theme.css`) and CKEditor package theme vars.
   - calendar Forma palette + any new component palettes using `:root`.
   - Source helpers: `apps/client/src/services/theme.ts` (CSS load order and
     `getThemeStyle`), `widgets/tab_row.ts`, `services/icon_packs.ts`, docs
     under `docs/User Guide/User Guide/Theme development/`.
2. Diff new `theme-next-light/dark` variables against `vendor/trilium/…` and
   update `src/styles/10-base.css`, `15-ck-bridge.css`, `60-special.css`.
   Look for newly added variables that reference `--main-*` at `:root`; if a
   component computes at `:root`, it needs a body-level bridge.
3. Diff theme CSS selectors the overrides target: tab wrapper classes, launcher
   IDs, `.fancytree-*`, `.ck-content` blocks, `.note-split::before/after`,
   `.note-title-widget`, `.status-bar`, `.breadcrumb`, `.dropdown-menu`,
   `.modal-content`, `.options-section`, `.empty-note`, etc.
4. Re-extract CodeMirror generated token classes in a code note and remap the
   compat block in `50-code.css` (see QA recipe).
5. Update `TRILIUM_TARGET` in `tokens.py`, header text in `build.py`,
   README/INSTALL/QA version strings, and re-verify font route/quirk
   (customResourceProvider) still behaves.
6. Rebuild, re-run contrast/verify, recreate QA rig against new version, run
   all QA, regenerate screenshots/import bundle/release, update QA evidence.
7. If a variable is removed/renamed upstream, delete the dead mapping only
   after checking no `var()` reference in generated CSS uses it and no core
   style depends on it. `verify_dist.py` catches referenced-but-undefined LAIN
   tokens, not stale overrides to removed Trilium vars.

## Release checklist

- [ ] `src/tokens.py` `VERSION` + literal version references updated if bumping.
- [ ] `python3 scripts/build.py` and `python3 scripts/build_icons.py` run;
      `dist/themes/manifest.json` byte counts current.
- [ ] `python3 scripts/check_contrast.py` → 96/96 (or updated pair count
      documented).
- [ ] `.venv/bin/python scripts/verify_dist.py` → all pass.
- [ ] Live QA 23/23, motif QA 14/14, icons 96/96 after reinstall (recreate rig if absent).
- [ ] Theme ZIP import bundle regenerated **after** final CSS/font build; verify
      its embedded CSS/font bytes match `dist/` (script asserts archive shape;
      a quick Python byte compare is cheap).
- [ ] Screenshots regenerated if visuals changed; inspect at least 01–06, 14.
- [ ] Docs updated: README counts/links, QA ratios/sizes/evidence, DESIGN
      architecture notes, INSTALL steps if behavior changed,
      THIRD_PARTY_NOTICES if assets changed, LICENSE untouched unless project
      license changes.
- [ ] `.venv/bin/python scripts/package_release.py` after docs/import bundle;
      latest `dist/releases/lain-trilium-theme-<ver>.zip` contains current docs
      and artifacts.
- [ ] Clean disposable rig/credentials; don't commit `tests/trilium*`,
      `.venv`, `auth.json`, tokens, `installed_notes.json`, `tests/shots`, or
      `dist/_package`.
- [ ] Commit/leave clean handoff note in this file if state changes.

## Known gaps / sensible next tasks (not required for v1.1.0)

- Visually test on Trilium Desktop (Electron) on Linux/macOS/Windows: native
  title bar, traffic lights, high-DPI, Mica/vibrancy disabled state.
- Script Trilium's real Print Note / PDF export flow and check it against
  `@media print`; current QA only checks computed print media.
- Add runnable smoke fixture for collections with events/cards (calendar has no
  events in demo vault, Kanban not exercised).
- Flesh out remaining special-view styling (Excalidraw/mind map/relation map
  currently mostly token-driven, not bespoke).
- Optional: reduce duplicated `STYLE_ORDER*` constants in `build.py` to one
  source; make `make_import_bundle.py` output filename read `VERSION` in
  docstring; add automated ZIP import QA script using saved/consented
  credentials (currently tested ad hoc with requests; reproduction steps
  above).
- More CRT motion (e.g. scanline roll, extra glitch variants) can be added in
  `90-motifs-crt.css`, but keep the "no motion on editable content" guardrail,
  add new selectors to the reduced-motion and contrast blocks, and extend
  `qa_motifs.py`. Hover motion should stay one-shot and low-duty.

## Quick reference

- **Hex/brand quick facts:** Real World = light/paper, Wired = dark/CRT,
  red `#B3261E`/`#FF5D5D`, teal `#0D6A6E`/`#5FE0C0`.
- **Key selectors:** `body#trilium-app` (root scope), `.note-split::before`
  (CRT corner brackets, pointer-events none), `.note-split::after` (CRT frame /
  active split ring), `.tab-row-widget .note-tab[active] .note-tab-wrapper`,
  `span.fancytree-node.fancytree-active::before`,
  `.ui-fancytree li > ul > li::before/::after` (directory wires),
  `.dropdown-menu.slash-command-menu::before`,
  `.dropdown-menu.quick-search-menu::before`,
  `.modal .modal-header::before` (terminal LEDs), `.ck-content pre`,
  `.ck-content blockquote`, `.admonition`, `.dropdown-menu`,
  `.modal .modal-content`, `.cm-editor .cm-content .ͼ…`.
- **Key options used by tests:** `theme` (one of six IDs), `layoutOrientation`
  (`vertical`/`horizontal`); tablet/phone via cookie `trilium-device`.
- **Font route / labels:** route `/custom/fonts/lain-mono.woff2`; label
  `customResourceProvider=fonts/lain-mono.woff2`; theme labels `appTheme`,
  `appThemeBase`; icon label `iconPack=ln`; attachment MIME `font/woff2`, role
  `file`.
- **Never commit:** real user vault credentials/cookies; current QA test
  credentials were disposable and deleted.
- **Contact/context:** requirements came from the user in this conversation:
  Trilium 0.109 (now just “Trilium”), two fixed themes + optional auto variant,
  both intensities, bundled open-licensed fitting font, optional custom icon
  pack. Keep those constraints if the user asks for further changes.
