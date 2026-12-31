# Installing LAIN in Trilium 0.109.x

LAIN themes are ordinary Trilium custom CSS themes: one CSS code note each,
labelled `#appTheme` + `#appThemeBase`, plus one shared font file note served
through a custom resource provider. Nothing is patched or installed into the
Trilium program directory, and all steps work on desktop and server the same
way.

Paths below are relative to the release archive root. In a source checkout the
same files live under `dist/`.

## Option A — Import the bundle (recommended)

`dist/releases/lain-trilium-theme-1.2.0-trilium-import.zip` is a clean Trilium
note export containing a parent note **LAIN Theme**, the font note and 24
theme notes across four accents.

1. In Trilium, create or pick a note where the theme notes should live.
2. Right-click that note → **Import into note** (or **Import** in the note
   menu).
3. Choose `lain-trilium-theme-1.2.0-trilium-import.zip`.
4. **Uncheck “Safe import”.** Trilium's ZIP importer treats imported notes
   conservatively in safe mode (it disables custom CSS/icon packs); LAIN's
   bundle contains only CSS text, a font file and a text note. If you want to
   inspect it first, it is a plain ZIP with `!!!meta.json`, an HTML note, 24
   `.css` files and one `.bin` font file — no scripts.
5. Import, then press `Ctrl+R` (or reload the desktop app).
6. Open **Menu → Options → Appearance → Theme**, or **Global menu → Theme**,
   and choose one of the **LAIN // …** entries.

You should now have a **LAIN Theme** note containing:

- **LAIN Mono** — a file note carrying
  `#customResourceProvider=fonts/lain-mono.woff2` (the Departure Mono WOFF2),
- 24 code notes labelled `#appTheme` / `#appThemeBase`: the six structural
  themes **LAIN // Real World — Balanced**, **LAIN // Wired — Balanced**,
  **LAIN // Real World — CRT**, **LAIN // Wired — CRT**,
  **LAIN // Auto — Balanced** and **LAIN // Auto — CRT** (Teal, original IDs),
  plus their **— Green**, **— Amber** and **— Violet** variants (suffixed IDs).

### Verify the font route

Open this URL in a browser on the same machine (adjust host/port for your
server; Trilium Desktop-as-server uses `http://localhost:37840` by default):

```text
http://localhost:8080/custom/fonts/lain-mono.woff2
```

It must download the 22 KB WOFF2. If it does not, the themes still load and
fall back to your system monospace stack; see [Font troubleshooting](#font-troubleshooting).

## Option B — Manual installation

Use this if you prefer not to import an archive, or if you are installing only
some themes.

### 1. Install the shared font note

1. Drag `dist/fonts/lain-mono.woff2` into the note tree (or use **Import into
   note**). Trilium creates a file note; rename it **LAIN Mono**.
2. Open its attributes (the list/check button in the status bar) and add:
   - name: `customResourceProvider`
   - value: `fonts/lain-mono.woff2`
3. Verify the URL above returns the font. The note must not be protected.

All 24 themes reference the same route. One font note is enough.

### 2. Create the theme notes

For each theme you want, create a **Code** note, set its language to **CSS**,
and paste the entire contents of the file below. Then add exactly these two
labels (attributes → labels):

| CSS file in `dist/themes/` | Note title (suggested) | Label `appTheme` | Label `appThemeBase` |
|---|---|---|---|
| `lain-real-balanced.css` | LAIN // Real World — Balanced | `lain-real-balanced` | `next-light` |
| `lain-wired-balanced.css` | LAIN // Wired — Balanced | `lain-wired-balanced` | `next-dark` |
| `lain-real-crt.css` | LAIN // Real World — CRT | `lain-real-crt` | `next-light` |
| `lain-wired-crt.css` | LAIN // Wired — CRT | `lain-wired-crt` | `next-dark` |
| `lain-auto-balanced.css` | LAIN // Auto — Balanced | `lain-auto-balanced` | `next` |
| `lain-auto-crt.css` | LAIN // Auto — CRT | `lain-auto-crt` | `next` |

That table covers the original **Teal** themes. The additional accent
families use the same six structural files with an accent suffix on filenames,
note titles and `appTheme` labels:

| Accent | ID suffix | Example CSS file | Example `appTheme` | Accent colors (Real / Wired) |
|---|---|---|---|---|
| Teal | *(none)* | `lain-wired-crt.css` | `lain-wired-crt` | `#0D6A6E` / `#5FE0C0` |
| Green | `-green` | `lain-wired-crt-green.css` | `lain-wired-crt-green` | `#2E6B3F` / `#7EDB9B` |
| Amber | `-amber` | `lain-wired-crt-amber.css` | `lain-wired-crt-amber` | `#8A5A00` / `#E5B45A` |
| Violet | `-violet` | `lain-wired-crt-violet.css` | `lain-wired-crt-violet` | `#5C4185` / `#C2A8FF` |

For non-teal accents, append ` — Green` / `— Amber` / `— Violet` to the
suggested note title, and keep the matching `-green` / `-amber` / `-violet`
suffix on the `appTheme` label.

Important:

- **Do not add `#appCss`.** That label applies CSS globally regardless of the
  selected theme. LAIN uses only `#appTheme` and `#appThemeBase`.
- Every theme needs a **unique `appTheme` value**. Duplicating an ID makes only
  one of the pair appear.
- The `appThemeBase` values select Trilium's modern Next base:
  `next-light` / `next-dark` for fixed modes, `next` for the Auto variants.
  Leaving it out falls back to the deprecated legacy light layout and LAIN
  will look wrong.

Each CSS file has its own labels repeated in the header comment.

### 3. Activate a theme

Go to **Menu → Options → Appearance → Theme** (or **Global menu → Theme**)
and pick the theme. Fixed themes let you override light/dark at will; the two
**Auto** themes follow the operating system's colour scheme live and ignore
the per-app override (Trilium notes this limitation for custom themes).

If you edit a theme note, press `Ctrl+R` (or `Ctrl+Shift+R`) to reload the
frontend. Switching themes from the Theme menu applies live without a reload.

## Optional: LAIN Icons pack

`dist/icon-pack/LAIN-Icons.zip` is a Trilium note export containing a JSON
code note **LAIN Icons** and its WOFF2 attachment. It is completely optional;
the themes do not depend on it.

### Install via ZIP

1. Pick a note to hold the pack (for example your **LAIN Theme** parent).
2. Right-click → **Import into note**, select `LAIN-Icons.zip`, **uncheck
   “Safe import”**, and import.
3. Press `Ctrl+R` and reload the app if the icon picker is already open.
4. Click a note's icon in its title row → **Filter** (funnel icon) → enable
   **LAIN Icons**. The picker header should read *“Search … icons across 2
   packs”*.
5. Pick an icon. The stored icon class looks like `ln ln-terminal` (prefix
   `ln`). The pack uses the outline 2 px Tabler set, recolored automatically by
   the active theme (currentColor).

Expected archive contents (safe to inspect before importing):

```text
!!!meta.json
LAIN Icons.json
LAIN Icons_lain-icons.woff2
```

The pack is a normal Trilium note export, so importing it with Safe import
*enabled* may add `#disabled:iconPack` and it will not appear in the picker.
Remove that label or re-import with Safe import off.

### Manual install (same result without importing a ZIP)

1. Create a Code note titled **LAIN Icons**, language **JSON**; paste
   `dist/icon-pack/manifest.json`.
2. Add a label `iconPack` with value `ln`.
3. Attach `dist/icon-pack/lain-icons.woff2` to the note (note menu →
   **Attachments** → upload). Make sure the attachment role is `file` and the
   MIME type shown is `font/woff2` — specifically `font/woff2`.
4. Refresh. The pack should show up in the icon picker filter.

### Icon names

96 icons are included. Open `dist/icon-pack/icons.json` for the full list with
display names and search aliases. A few examples (`ln ln-<key>`):

`terminal`, `terminal-2`, `prompt`, `code`, `device-desktop` (displayed as
*NAVI*), `device-tv-old`, `device-audio-tape`, `cpu`, `brain-circuit`,
`circuit-terminal`, `ghost`, `network`, `topology-star-3`, `antenna-bars-4`,
`building-broadcast-tower`, `satellite`, `eye`, `bug`, `virus`, `robot`,
`alien`, `ufo`, `school`, `mood-kid`, `coffee`, `notebook`, `key`, `lock`.

Search terms include themed aliases such as `wired`, `navi`, `protocol`,
`real world`, `bear`, `protocol 7` and `ghost in the wire`.

### Remove or disable the pack

Remove the `#iconPack` label from the **LAIN Icons** note (or delete the note)
and refresh. Notes that used `ln …` icons simply show no icon in the tree;
nothing else breaks, and the themes keep working.

## Subpath deployments

Themes reference the font at the absolute path
`/custom/fonts/lain-mono.woff2`. If your Trilium server is served under a
subpath (for example `https://host/trilium/`), the browser will request the
wrong location. In each installed theme note, replace

```css
url("/custom/fonts/lain-mono.woff2")
```

with the relative form Trilium recommends for subpath deployments:

```css
url("../../../custom/fonts/lain-mono.woff2")
```

Verify the font loads in DevTools → Network. Themes otherwise need no network
requests.

## Updating

1. Open each theme note and replace its entire content with the newer CSS file
   (or delete old notes and re-import the new bundle).
2. Keep the same `appTheme` and `appThemeBase` labels. If you only replace
   content, your selected theme updates after `Ctrl+R`.
3. Font and icon pack are independent; update them only if their release notes
   say so.

## Uninstalling

- Select a built-in theme (for example **Modern**) in Appearance.
- Delete the LAIN theme notes you installed and, if unused, the **LAIN Mono**
  note and the **LAIN Icons** note. No files outside your Trilium database were
  changed.

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Theme is in the list but looks like the old default light layout | Missing or wrong `appThemeBase`. Use `next-light`, `next-dark` or `next` as listed above. |
| One of a pair of themes is missing from the list | Two notes share the same `appTheme` value. Search `#appTheme` and remove or rename the duplicate. |
| Theme does not appear at all | `appTheme` typo, note is protected, or frontend not refreshed. Check the label and press `Ctrl+R`. |
| All UI changes apply even after switching to another theme | You added `#appCss` instead of `#appTheme`. Remove `#appCss`. |
| Fonts look like generic monospace | <a name="font-troubleshooting"></a> The **LAIN Mono** note is missing, protected, mislabelled, or the URL is not reachable. Check `#customResourceProvider=fonts/lain-mono.woff2` and open `/custom/fonts/lain-mono.woff2`. Under a subpath, apply the relative URL fix above. The font is only an accent; fallback is deliberate. |
| Auto theme does not react to OS change | Verify both scripts load (`theme-next-light.css` + `theme-next-dark.css`) and you picked **LAIN // Auto …**, not a fixed theme. OS colour changes may take a second; the base app must receive `prefers-color-scheme`. |
| Icon pack missing from picker | Check the `#iconPack=ln` label is present and not `#disabled:iconPack`; check the attachment MIME is `font/woff2` with role `file`; check the backend log for duplicate prefix or invalid manifest warnings; refresh the client. |
| Icons show as empty boxes | The WOFF2 attachment is missing or the pack's font failed to load (`/api/icon-packs.css` and DevTools Network). Reinstall the pack. |
| After switching from dark to light with Dark Reader, page is still dark | This is a known Dark Reader/Trilium interaction: reload the page (`Ctrl+R`). Dark themes set `--theme-style: dark` so Dark Reader leaves them alone. |
| E-ink display looks plain white | Expected: Trilium's E-ink mode replaces custom themes with its own accessible e-ink stylesheet while enabled. |
| CRT flicker too much | Use the Balanced variant. CRT's animation is also disabled automatically by your OS's *reduce motion* setting. |

## What gets synced

The theme notes, font note and icon pack are ordinary notes, so Trilium sync
carries them to your devices. The selected theme is a per-device appearance
setting, as with built-in themes; pick **LAIN // Auto …** on each device if you
want automatic day/night switching, or choose a fixed theme per device.
