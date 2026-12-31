# LAIN — a Serial Experiments Lain inspired theme family for Trilium

Two worlds, two intensities, four accents, one design system. Built for
**Trilium 0.109.x** with the modern `next` theme engine.

![LAIN // Wired — CRT](docs/screenshots/v1.2.0/04-wired-crt-text.png)

**Real World** is daylight: warm paper, faded beige monitor plastic, ink-black
text, and a signal-red register mark. **Wired** is the screen at night:
blue-black CRT glass, phosphor accent (teal by default), cool off-white ink, and the same red mark
keeping track of where you are. **Balanced** is a quiet daily driver. **CRT**
adds scanlines, phosphor glow, registration brackets, a flickering brand mark,
a Wired pane grid, live tree-wire pulses, terminal-window motion and a
glitching mode name — all kept out of your reading column. Both intensities
join the file tree with twisted-pair directory wires, and dialogs, `/` command
palettes and search popups wear terminal titlebars.

Every structural theme ships with four accent palettes: **Teal** (the default),
**Green**, **Amber**, and **Violet**. The accent drives links, primary buttons,
tree wires, selection, code strings and — in Wired — the CRT glow, pane grid and
empty-state ghost; signal red stays reserved for focus, errors and active marks.

Looks best with Horizontal launcher bar orientation enabled.

> Unofficial fan theme. Not affiliated with the rights holders of *Serial
> Experiments Lain*. No official art, logos or screenshots are bundled.

## What's in the box

| Base theme (shown in Trilium) | Base theme ID | Mode | Base | Intensity |
|---|---|---|---|---|
| LAIN // Real World — Balanced | `lain-real-balanced` | Fixed light | `next-light` | Balanced |
| LAIN // Wired — Balanced | `lain-wired-balanced` | Fixed dark | `next-dark` | Balanced |
| LAIN // Real World — CRT | `lain-real-crt` | Fixed light | `next-light` | CRT / Glitch |
| LAIN // Wired — CRT | `lain-wired-crt` | Fixed dark | `next-dark` | CRT / Glitch |
| LAIN // Auto — Balanced | `lain-auto-balanced` | Follows OS | `next` | Balanced |
| LAIN // Auto — CRT | `lain-auto-crt` | Follows OS | `next` | CRT / Glitch |

Each base theme ships in four accents:

| Accent | ID suffix | Real World accent | Wired accent | Example ID |
|---|---|---|---|---|
| **Teal** (default) | *(none)* | `#0D6A6E` | `#5FE0C0` | `lain-wired-crt` |
| **Green** | `-green` | `#2E6B3F` | `#7EDB9B` | `lain-wired-crt-green` |
| **Amber** | `-amber` | `#8A5A00` | `#E5B45A` | `lain-wired-crt-amber` |
| **Violet** | `-violet` | `#5C4185` | `#C2A8FF` | `lain-wired-crt-violet` |

The original six IDs are Teal for backwards compatibility. Non-teal variants
append the accent to both the ID and the displayed title, for example
`LAIN // Wired — CRT — Green`.

- **24 self-contained CSS themes** in `dist/themes/` (six structural variants
  × four accents; ~105–127 KB each, unminified, no imports, no remote requests).
- **Bundled font** — Departure Mono 1.500 (SIL OFL 1.1), served through a
  Trilium custom resource provider as `/custom/fonts/lain-mono.woff2`.
- **Optional icon pack** — LAIN Icons: 96 outline glyphs curated from Tabler
  Icons 3.65.0 (MIT), built as a 15 KB WOFF2 subset and packaged as a
  Trilium-importable ZIP in `dist/icon-pack/`.
- **One-step import bundle** —
  `dist/releases/lain-trilium-theme-1.2.0-trilium-import.zip` contains the
  font note and all 24 accent themes inside a "LAIN Theme" parent note.
- **Docs** — installation, design notes, QA evidence, third-party notices, and
  nineteen screenshots in `docs/screenshots/v1.2.0/`.

## Quick start

The fastest route is the import bundle; full manual steps, troubleshooting and
the icon pack instructions are in **[INSTALL.md](INSTALL.md)**.

1. In Trilium, create or pick a note to hold themes (for example a new note
   called **LAIN Theme**).
2. Right-click it → **Import into note**, choose
   `dist/releases/lain-trilium-theme-1.2.0-trilium-import.zip`, uncheck
   **Safe import**, and import.
3. Press `Ctrl+R` to refresh. Open **Menu → Options → Appearance → Theme** (or
   **Global menu → Theme**) and pick any of the 24 **LAIN // …** entries.
4. Confirm the font note **LAIN Mono** carries
   `#customResourceProvider=fonts/lain-mono.woff2`. Without it monospace text
   falls back to your system monospace font — everything else still works.

Optional: import `dist/icon-pack/LAIN-Icons.zip` the same way (Safe import off)
to add the **LAIN Icons** pack to the note-icon picker.

## Screenshots

| Real World — Balanced | Wired — Balanced |
|---|---|
| ![Real World Balanced](docs/screenshots/v1.2.0/01-real-world-balanced-text.png) | ![Wired Balanced](docs/screenshots/v1.2.0/02-wired-balanced-text.png) |
| **Real World — CRT** | **Wired — CRT** |
| ![Real World CRT](docs/screenshots/v1.2.0/03-real-world-crt-text.png) | ![Wired CRT](docs/screenshots/v1.2.0/04-wired-crt-text.png) |
| **Real World CRT — empty state** | **Wired CRT — empty state** |
| ![Real World CRT empty state](docs/screenshots/v1.2.0/05-real-world-crt-empty.png) | ![Wired CRT empty state](docs/screenshots/v1.2.0/06-wired-crt-empty.png) |

More: [Wired code note](docs/screenshots/v1.2.0/07-wired-balanced-code.png) ·
[calendar](docs/screenshots/v1.2.0/08-wired-calendar.png) ·
[options dialog](docs/screenshots/v1.2.0/09-wired-options.png) ·
[theme menu](docs/screenshots/v1.2.0/10-theme-menu.png) ·
[Auto following dark OS](docs/screenshots/v1.2.0/11-auto-balanced-dark.png) ·
[horizontal layout](docs/screenshots/v1.2.0/12-wired-balanced-horizontal.png) ·
[mobile](docs/screenshots/v1.2.0/13-wired-balanced-mobile.png) ·
[font + icon pack specimen](docs/screenshots/v1.2.0/14-lain-font-and-icons.png) ·
[zen mode](docs/screenshots/v1.2.0/15-wired-balanced-zen.png) ·
[`/` command palette](docs/screenshots/v1.2.0/16-wired-crt-command-palette.png).

Accent previews (Wired CRT): [Green](docs/screenshots/v1.2.0/17-wired-crt-green.png) ·
[Amber](docs/screenshots/v1.2.0/18-wired-crt-amber.png) ·
[Violet](docs/screenshots/v1.2.0/19-wired-crt-violet.png).

## Design in one minute

- **Notes are the screen.** Editor, code and content surfaces stay solid and
  readable. Scanlines, overlays, glows, brackets and glitches live in chrome,
  empty states and framing only. The Wired CRT grid stays on the side-pane
  backgrounds, never on the note column.
- **The tree is wired.** Nested notes hang from a teal twisted-pair trunk with
  square jacks, brightening on hover and pulsing gently along the active branch
  in CRT.
- **Windows are terminals.** Standard dialog headers carry status LEDs (the
  Options dialog keeps its stock button-only header); the `/` command palette
  and quick-search results wear a mono title strip; CRT adds a power-on
  flicker and a one-shot hover glitch on chrome controls.
- **Zen keeps the title.** When zen mode hides the inline note title, the
  sticky title row reappears with the note icon and editable title.
- **Red is a scalpel.** Signal red marks the active note, active tab, caret,
  focus, errors and the brand mark — not ordinary content.
- **Accent is the Wired.** Teal (default), Green, Amber or Violet drives links,
  primary actions, tree wires, code strings and selection; Wired CRT also
  paints its glow, pane grid and empty-state ghost with the accent.
- **Departure Mono as accent.** A pixel/terminal monospace for tabs, status
  bar, metadata, shortcuts, code language tags and empty-state labels. Body
  copy stays in Inter or your chosen Trilium font.
- **CRT is opt-in and guarded.** `prefers-reduced-motion` removes the flicker
  and glitch animation; `prefers-contrast: more` removes scanlines and glow;
  direct print media is always a clean white sheet. See [DESIGN.md](DESIGN.md).

## Repository map

```text
lain-trilium-theme/
  README.md · INSTALL.md · DESIGN.md · QA.md · LICENSE · THIRD_PARTY_NOTICES.md
  src/
    tokens.py                 # single source of truth for colour + theme matrix
    styles/                   # CSS partials: base, chrome, controls, content, code…
  scripts/
    build.py                  # tokens + partials → 24 standalone CSS themes
    build_icons.py            # curated Tabler subset → WOFF2 + manifest + ZIP
    check_contrast.py         # WCAG contrast audit of tokens (384 pairs)
    verify_dist.py            # CSS parse, labels, tokens, assets, ZIP structure
    package_release.py        # assembles dist/releases/lain-trilium-theme-<ver>.zip
  vendor/                     # pinned upstream font / Tabler assets (dev only)
  icon-pack/icons.json        # curated 96-icon list with display names + aliases
  dist/
    themes/                   # 24 CSS files + manifest.json
    fonts/                    # lain-mono.woff2 + OFL license
    icon-pack/                # manifest, subset WOFF2, LAIN-Icons.zip, licenses
    releases/                 # import bundle + full release archive
  docs/screenshots/v1.2.0/   # curated screenshots from live Trilium 0.109.1
  tests/                      # QA scripts, fixture content, screenshots capture, evidence JSON
  requirements-dev.txt        # fonttools, brotli, tinycss2, playwright
```

## Build from source

Requirements: Python 3.12+, `fonttools` and `brotli` for the icon subset and
icon checks, `tinycss2` for the full CSS parse check, and Playwright for the
live QA/screenshot scripts. Node is not required.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium
python3 scripts/build.py            # regenerate dist/themes/*.css + fonts/
python3 scripts/build_icons.py      # regenerate dist/icon-pack/*
python3 scripts/check_contrast.py   # WCAG audit of src/tokens.py (stdlib only)
.venv/bin/python scripts/verify_dist.py
# optional, against a disposable Trilium 0.109.1 at http://127.0.0.1:8080
# with demo content, tests/etapi_token.txt and tests/auth.json prepared:
#   python3 tests/install_to_instance.py --with-icons
#   python3 tests/create_fixtures.py
#   .venv/bin/python tests/qa_functional.py
#   .venv/bin/python tests/qa_motifs.py
#   .venv/bin/python tests/qa_icons.py
#   .venv/bin/python tests/make_screenshots.py
#   .venv/bin/python tests/make_import_bundle.py
.venv/bin/python scripts/package_release.py  # dist/releases/lain-trilium-theme-1.2.0.zip
```

The generated CSS is deliberately readable rather than minified: Trilium
custom themes are CSS notes people edit by hand, and readable output makes
version-specific tweaks reviewable.

## Compatibility and limits

- **Tested with Trilium 0.109.1** (Linux server UI in Chromium; desktop uses
  the same renderer and stylesheets). The modern theme's variable names are
  marked beta upstream; if a future Trilium renames selectors, adjust
  `src/styles/15-ck-bridge.css`, `src/styles/60-special.css` and the CodeMirror
  block at the end of `src/styles/50-code.css`.
- **CodeMirror syntax colours** are overridden from the generated token classes
  of Trilium 0.109's bundled CodeMirror build. They are scoped to
  `.cm-content .ͼ…` selectors and pinned by QA. If you choose a different
  built-in code theme and want its colours instead, remove that final section
  of `src/styles/50-code.css`.
- **Auto themes follow the OS colour scheme.** Trilium's own UI notes that
  per-app colour-scheme overrides are unavailable for custom themes; choose a
  fixed Real World or Wired theme if you want to override the OS.
- **Not themed:** Trilium's separate print view / presentation slides rendered
  in isolated documents, PDF.js viewer contents, share pages and the pre-login
  screen. Direct print media from the app is forced to clean light colours.
- **Icon pack** glyphs come from Tabler Icons (MIT), not original drawings;
  display names and `LAIN` aliases are original. It is optional.

## Credits and licenses

Made with love in collaboration with DeepSeek V4.1 Flash 1214 Free + Paid 

Original theme CSS, build scripts, icon-pack manifest and documentation: MIT
(see [LICENSE](LICENSE)). Departure Mono: SIL OFL 1.1, Helena Zhang. Tabler
Icons 3.65.0: MIT, Paweł Kuna and contributors. Full texts, sources and exact
modifications are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
