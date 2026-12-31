# Design notes

## The idea: two worlds, two intensities, four accents

LAIN is organised around the show's central split rather than around "a dark
mode with inverted colours".

| | **Real World** (light) | **Wired** (dark) |
|---|---|---|
| Mood | Overexposed suburban daylight, warm paper, faded beige computer plastic | A blue-black CRT room at night, phosphor accent (teal default), cool glass |
| Editor ground | `#F3F1EA` warm paper | `#0C1114` blue-black |
| Chrome | Beige concrete (`#DCD9CF`, `#E8E6DE`) | Deepest black-green (`#070A0C`, `#11181D`) |
| Ink | `#1C2022` | `#D9E3DF` |
| Signal red | `#B3261E` | `#FF5D5D` |
| Wired teal | `#0D6A6E` | `#5FE0C0` |

Each world ships at two **intensities**:

- **Balanced** — flat surfaces, square geometry, a red launcher mark and active
  tab register line, a faint 32 px drafting grid inside an empty note, red and
  teal signals used sparingly, and static twisted-pair directory wires joining
  the tree. Terminal-window framing and mono title strips appear on dialogs and
  command/search popups. No looping animation.
- **CRT / Glitch** — the same system plus scanlines on chrome, phosphor halos
  on controls, a vignetted CRT frame around the note with red/teal registration
  brackets, a slow low-duty flicker on the red brand mark, a red/teal-ghosted,
  occasionally clipped `現実` / `ワイヤード` watermark in an empty note, a
  phosphor-teal drafting grid across the Wired side panes, live glowing tree
  wires, terminal power-on flicker / LEDs on dialogs and popups, and a
  one-shot hover glitch on chrome controls. Nothing in the reading or editing
  column is animated, overlaid or blurred.

Every structural theme ships in four accents. Teal is the original palette;
Green, Amber and Violet override the `--lain-teal*` accent tokens (links,
buttons, wires, selection, syntax strings/builtins), the accent-tinted selected
row and selection ground, the empty-state ghost, and in Wired the CRT glow.

| Accent | Real World | Wired | Wired glow |
|---|---|---|---|
| Teal (default) | `#0D6A6E` | `#5FE0C0` | `rgba(95, 224, 192, 0.4)` |
| Green | `#2E6B3F` | `#7EDB9B` | `rgba(126, 219, 155, 0.4)` |
| Amber | `#8A5A00` | `#E5B45A` | `rgba(229, 180, 90, 0.4)` |
| Violet | `#5C4185` | `#C2A8FF` | `rgba(194, 168, 255, 0.4)` |

Signal red remains unchanged across all accents, and each accent keeps the
same surface, ink and border palette. The original six theme IDs are the Teal
variants; other accents append `-green`, `-amber` or `-violet`.

The **Auto** variants package the same Balanced or CRT system as one theme
whose semantic tokens switch under `@media (prefers-color-scheme: dark)`.

## Rules the CSS follows

1. **Notes are the screen.** Editor backgrounds are solid. No scanline,
   grain, grid or glow is ever painted across `.ck-content`, CodeMirror
   content, or menus. Chrome effects stay on shell elements (`#launcher-pane`,
   side panes, tab rail, status bar, quick-search field, dialog/toast headers,
   terminal title strips). The Wired CRT pane grid sits on the side-pane
   surfaces behind the tree and right pane, and on empty notes, never on the
   reading column; Balanced keeps the pane surfaces flat. The CRT frame
   brackets use `pointer-events: none` and sit below menus and dialogs.
2. **Red is a scalpel, accent is the Wired.**
   - Red: launcher brand mark, launcher register line, active tree bar and
     icon, active tab register line and icon, caret, focus ring, errors,
     destructive hover, user search highlight, current find result.
   - Accent (Teal default; Green/Amber/Violet alternatives): links, primary
     buttons, selection, code-block spine and strings, success ticks, active
     TOC/hover accents, tree wires, CRT glow and pane grid.
   - Amber / blue / violet / green: warnings, info, secondary syntax and
     success. Syntax never uses red except for errors.
3. **Square, printed, flat.** 2 px radii replace the Next theme's rounded
   cards, pills, floating 8–10 px tabs and glass menus. Main note splits are
   framed rather than floating. Opaque menus, dialogs and tooltips replace
   backdrop blur.
4. **Mono is an accent, not a sentence.** Tabs and note body stay in Inter
   (or the reader's chosen Trilium font) for comfortable reading. Departure
   Mono carries metadata and machine voices: quick-search placeholder and
   labels, status bar/breadcrumbs, right-pane section headings, dialog title
   strips, keyboard shortcuts, callout/badge labels, code language tags,
   tooltips, font specimen and empty-state readouts.
5. **Identity has a budget.** Outside the empty state, a user sees at most a
   red mark, a red register line, square framing and typographic detail. The
   full CRT vocabulary is reserved for empty states, framing and the optional
   icon pack.
6. **Everything degrades.** The font falls back to system monospace; Balanced
   exists for people who dislike motion and contains no animation rules at
   all; `prefers-reduced-motion` removes the flicker, glitch, boot and wire
   pulse; `prefers-contrast: more` removes scanline/glow/grid layers and
   tightens text shadows; print media forces white paper regardless of the
   active theme and clears the pane grid.

## Palette and contrast

`src/tokens.py` is the single source of truth. `scripts/check_contrast.py`
parses the same tokens and checks **384 pairs** (48 per mode × 4 accents): body/muted/faint
text on editor, tree, launcher, raised surfaces, hover/active/selected states
and inputs; red/teal/amber/blue/violet/green signals; label-on-fill pairs;
selection, find and current-find highlights; 3:1 control borders and focus
rings; and all 13 syntax colours on the code surface. All 384 pass on v1.2.0
(see QA.md). Semi-transparent hover tints are composited over the editor
surface for the check.

Starting token values:

| Token | Real World | Wired | Role |
|---|---|---|---|
| `--lain-bg` | `#F3F1EA` | `#0C1114` | Editor / reading surface |
| `--lain-bg-pane` | `#E8E6DE` | `#11181D` | Tree, right pane |
| `--lain-bg-deep` | `#DCD9CF` | `#070A0C` | Launcher, tab rail, status bar |
| `--lain-bg-elevated` | `#FBFAF6` | `#172127` | Menus, modals, cards |
| `--lain-bg-input` | `#F8F6F0` | `#0E1519` | Fields |
| `--lain-bg-code` | `#EAE7DD` | `#090F12` | Code blocks |
| `--lain-fg` | `#1C2022` | `#D9E3DF` | Body text |
| `--lain-fg-muted` | `#4F585A` | `#8A9B98` | Secondary text |
| `--lain-border` | `#C9C6BA` | `#243138` | Hairlines |
| `--lain-border-strong` | `#7E7B70` | `#64767D` | Control borders (3:1) |
| `--lain-red` / `--lain-focus` | `#B3261E` | `#FF5D5D` | Signal / focus |
| `--lain-teal` | `#0D6A6E` | `#5FE0C0` | Accent (Teal shown); Green/Amber/Violet override |
| `--lain-amber` | `#8A5A00` | `#E5B45A` | Warning / numbers |
| `--lain-blue` | `#34558B` | `#8AB4F8` | Info / keywords, properties |
| `--lain-violet` | `#5C4185` | `#C2A8FF` | Important / functions, meta |
| `--lain-green` | `#2E6B3F` | `#7EDB9B` | Success |
| `--lain-selection-bg` | `#C7E0DB` | `#1C4B45` | Text selection |
| `--lain-find-bg` / current | `#F3D98B` / `#B3261E` | `#4F411C` / `#FF5D5D` | Find highlights |

Syntax tokens (`--lain-syn-*`) use those same hues: keywords blue, strings
teal, numbers amber, functions violet, comments muted italic, punctuation/operator
neutral, errors red.

## Typography

- **UI & body:** `"Inter", "Segoe UI", system-ui, sans-serif` (Inter ships
  with Trilium's Next base). The theme does not override Trilium's per-area
  font-size settings. Headings in notes use weights 600–650.
- **Accent mono:** Departure Mono 1.500 by Helena Zhang, bundled unmodified as
  `lain-mono.woff2` and exposed via the single `@font-face` family
  `"LAIN Mono"`. Fallback chain: `ui-monospace, "Cascadia Mono", "Roboto Mono",
  monospace`.
- Departure Mono is a pixel-grid font designed for 11 px multiples; the theme
  uses 10–12 px for micro-labels and 22 px for display/labels (empty-state
  kanji falls back to a system CJK face because Departure Mono has no CJK
  glyphs). Only Regular 400 exists, so mono labels set weight 400 rather than
  letting the browser synthesise bold.
- CodeMirror and code blocks use Trilium's monospace stack (JetBrains Mono by
  default), not Departure Mono, preserving code legibility and ligature
  settings.

## Component notes

- **Launcher:** deepest surface, a 2 px red register line inset at the top
  (vertical rail) or bottom (horizontal rail), red brand mark (the inline SVG
  paths are tinted via CSS), hover states in red-soft.
- **Tree:** flat rows (2 px radius, 1 px gap), active row gets a 3 px red bar,
  active icon goes red, selection uses a teal wash instead of Next's white
  pill; buttons square off. Nested rows hang from a static twisted-pair wire
  drawn in the indent gutter (`li::before` trunk, `li::after` tap + square
  jack), teal-cased and aligned to each row's centre; hidden/filtered siblings
  are skipped when terminating the trunk, and RTL mirrors the jack to the
  start edge. Hover/active rows brighten their own wire; CRT adds a phosphor
  glow and a low-duty pulse on the active wire.
- **Tabs:** deep rail, active tab is a paper tab with a 2 px red top line and
  an editorial border; close hover turns red; horizontal layout keeps the same
  rail across the top.
- **Quick search:** bordered `input-group`, red focus outline/glow, mono
  uppercase placeholder. The filter bar in the right pane follows form field
  styling.
- **Note title / zen:** borderless at rest; hover shows a hairline; focus is a
  2 px red outline with the paper ground. The page icon stays square rather
  than a bubble. Zen mode hides the inline title and leaves `.hide-title` on
  the sticky title row; LAIN restores the title widget and icon in zen so the
  note title header remains visible and editable.
- **Reader content:** blockquotes are flat slips with a 3 px teal spine and no
  curly quote ornaments; admonitions are flat tinted sheets with a 3 px accent
  spine, reusing the blue/teal/violet/red/amber signals; code blocks are
  terminal cards with a teal spine and mono uppercase language badge; inline
  code is a bordered chip; tables are ruled with a muted header and subtle
  zebra; horizontal rules are a 32 px red register mark continuing as a
  hairline.
- **Menus/dialogs:** opaque, 1–2 px strong border, hard offset shadows
  (4×4 px menus, 8×8 px modals), mono uppercase section headings, title strips
  on dialog headers. Standard dialog headers become desktop terminal titlebars
  with three square status LEDs (red/amber/teal) and a subtle top register
  line; the `/` command palette and quick-search popups carry a 24 px mono
  title strip (`LAIN://COMMAND`, `LAIN://QUICK SEARCH`) with the same LED
  cluster. The Options dialog's floating button-only header and the
  jump-to-note search header are intentionally left without LEDs so their
  stock geometry and close-button hit targets are preserved. Ordinary context
  menus stay simple square menus without a title strip. CRT adds frame glow,
  titlebar scanlines/glow, low-duty flicker, a one-shot opacity-only
  power-on boot animation on dialogs, and a hover glitch on titlebar text.
- **CodeMirror:** transparent editor background over the paper/screen, pane
  coloured gutter, red active line number and caret, teal matching-bracket
  outline, flat search/replace panel, custom token palette.
- **Collections/calendar:** FullCalendar's Forma palette variables are
  restated on the app body (primary = red, events = teal spine on elevated
  paper, `Monday` headers in mono uppercase), avoiding the root-level defaults
  resolving to Trilium's base palette.
- **Motion (CRT only):** three keyframes complement the existing brand
  flicker and empty-state ghost shift: `lain-window-boot` (280–300 ms
  opacity-only dialog power-on beacon), `lain-hover-glitch` (240–260 ms
  one-shot red/teal ghost split on hovered launcher buttons, tabs, action
  icons, status/breadcrumb items and terminal titlebars) and `lain-wire-pulse`
  (active tree wire slow pulse; one-shot on hover). Hover motion is wrapped in
  `(hover: hover) and (pointer: fine)`; nothing targets note content, code or
  menu rows. All three vanish under `prefers-reduced-motion` and
  `prefers-contrast: more`, and Balanced files contain no `@keyframes lain-*`.
- **Auto themes:** all shared rules reference `--lain-*` tokens only. In Auto
  files, `#trilium-app` gets the Real World token set plus
  `--theme-style-auto: true`; a single `@media (prefers-color-scheme: dark)`
  block replaces the tokens with Wired values (including `--lain-color-scheme:
  dark`, `--lain-mermaid: dark` and CRT effect alphas). That mirrors Trilium's
  own `next` base, which swaps `theme-next-light.css` and
  `theme-next-dark.css` under the same media query.

## Trilium 0.109 implementation details

- **Scope:** everything is scoped to `body#trilium-app` (`#trilium-app`) so it
  beats the later-loaded Next base stylesheets without a wall of
  `!important`. The few deliberate `!important`s cover base declarations that
  are themselves `!important` (tab wrapper, blockquotes, print resets,
  custom-property caps).
- **Variable bridge:** `src/styles/10-base.css` maps 320 Next theme variables
  (surfaces, tabs, launcher vertical/horizontal, forms, menus, modals, quick
  search, logs, search syntax, collections, task states, tooltips, scrollbars)
  to the semantic tokens. Unused Next variables fall through to the base
  theme only where they are numeric/geometric and safe (e.g. shadow opacity,
  some space-usage chart saturations adjusted separately).
- **Root-composed stylesheets:** `ckeditor-theme.css` and FullCalendar's
  `palette.css` compose their values at `:root`, before the body-scoped
  palette exists. `src/styles/15-ck-bridge.css` restates CKEditor's colour
  variables on `#trilium-app`; `src/styles/60-special.css` does the same for
  `--fc-forma-*`. Adaptive text/table colour limits are set on the app body
  too.
- **Window background effects:** `:root:has(#trilium-app) {
  --allow-background-effects: false; }` makes Trilium's capability check
  (which reads `documentElement`) disable native Mica/vibrancy and the
  `theme-supports-background-effects` body class. Surfaces are opaque by
  design; no `backdrop-filter` glass is used in app menus, dialogs, modal
  headers or tooltips.
- **Generated CodeMirror classes:** Trilium 0.109's CodeMirror 6 emits token
  classes named `ͼ…` from the active code-note theme (default
  `default:vs-code-light` / `default:vs-code-dark`). The last section of
  `src/styles/50-code.css` overrides those classes with the LAIN syntax tokens
  under `!important`, scoped to `.cm-editor .cm-content`. This is the most
  version-sensitive part of the theme and is documented as such; remove that
  section to use stock code-note themes.
- **No imports / no network:** each generated CSS file is standalone for a
  Trilium CSS-note URL. `@font-face` is the only external asset and points to
  the instance-local custom resource provider.
- **Compatibility footprint:** selectors specific to 0.109 are concentrated
  in `15-ck-bridge.css`, `60-special.css`, the CodeMirror block of `50-code.css`
  and a few `:has()` capability rules in `10-base.css`.

## Customising

- **Change colours or metadata:** edit `src/tokens.py`, then run
  `python3 scripts/build.py` and reinstall/paste the regenerated CSS. Fix any
  contrast failures with `python3 scripts/check_contrast.py`.
- **Add an accent:** add an entry under `ACCENTS` in `src/tokens.py` with
  `title`, `real` and `wired` override maps. `THEMES` automatically expands it
  across all six structural variants with a suffixed ID and title; rebuild,
  run contrast across all accents, and update the release bundle.
- **Change a single installed theme without rebuilding:** every generated file
  starts with the `--lain-*` token block on `#trilium-app`. Editing those
  values cascades through the whole theme. For Auto, edit both the top block
  and the `@media (prefers-color-scheme: dark)` block.
- **Dial down CRT:** edit or remove rules in `src/styles/90-motifs-crt.css`.
  Balanced files do not include that partial at all.
- **Use a different icon or font:** replace the font note/route and update the
  `@font-face` URL; or keep the existing route and drop in another WOFF2 named
  `lain-mono.woff2` (keep OFL-compatible licensing and notices). For icons,
  an icon pack is independent of the CSS; build your own manifest/font using
  the format documented by Trilium.
- **Add an icon pack?** No theme change is needed; icons inherit
  `currentColor` and automatically follow the active mode.

## What is intentionally not styled

- Trilium's dedicated print/export view and static share pages (the theme only
  provides a clean direct `@media print` fallback).
- Slide/presentation documents rendered in isolated frames, the PDF.js viewer
  and the pre-login screen.
- Note content colours chosen by the user beyond Trilium's adaptive contrast
  clamps (re-tuned in `15-ck-bridge.css` so user-picked text, highlights and
  table borders stay legible on paper and screen).
