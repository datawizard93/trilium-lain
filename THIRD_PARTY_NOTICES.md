# Third-party notices

LAIN is an unofficial fan theme. It is not affiliated with, sponsored by, or
endorsed by the rights holders of *Serial Experiments Lain*. No official
artwork, logos, screenshots, audio, fonts from the production, or copied
interface assets are included. The visual language is built from original CSS:
palette, geometry, register marks, scanlines, corner brackets and two pieces of
original system-font microcopy (`現実` / `ワイヤード`).

## Departure Mono

- **Asset:** `DepartureMono-Regular.woff2`, redistributed unmodified as
  `lain-mono.woff2` (22,496 bytes, v1.500).
- **Designer:** Helena Zhang ([helenazhang.com](https://helenazhang.com)).
- **Source:** <https://github.com/rektdeckard/departure-mono> (tag `v1.500`).
- **License:** SIL Open Font License, Version 1.1.
  Copyright 2022–2024 Helena Zhang.
- **License copy:** `vendor/departure-mono/OFL.txt`,
  `dist/fonts/DepartureMono-OFL.txt`.
- **Use in this project:** display / micro-label font under the CSS family name
  `"LAIN Mono"`. Only the monospace accent is set in this face; body text stays
  in Inter or the reader's selected font. The font is not sold on its own and
  the upstream font name / copyright notice is preserved.

## Tabler Icons

- **Assets:** 96 outline glyphs selected from `@tabler/icons-webfont` 3.65.0
  and `@tabler/icons` 3.65.0 metadata, subset into `lain-icons.woff2`; new
  manifest keys and search aliases in `icon-pack/icons.json`.
- **Author:** Paweł Kuna and Tabler Icons contributors.
- **Source:** <https://github.com/tabler/tabler-icons> (v3.65.0).
- **License:** MIT License, Copyright (c) 2020–2026 Paweł Kuna.
- **License copy:** `vendor/tabler-icons/LICENSE`,
  `dist/icon-pack/Tabler-Icons-MIT.txt`.
- **Changes:** glyphs are subset from the outline 2px webfont while keeping
  their private-use codepoints; display names and aliases were written for
  LAIN Icons. The icon pack is optional and installed separately from the
  themes.

## Fonts supplied by Trilium (not redistributed here)

The themes name `"Inter"` for interface/body text and fall back to Trilium's
bundled `"JetBrains Mono"` / system monospace. Neither font is bundled in this
project; they come with the Trilium application. No font files from Trilium
are redistributed in this repository or its release archives.

## Trilium

Trilium is a separate open-source project. No Trilium source code is included
in this theme package. `vendor/trilium/` (not shipped in the release archive)
contains reference stylesheets from TriliumNext/Trilium tag `v0.109.1` used
while mapping theme variables, under Trilium's own AGPL-3.0 license.
