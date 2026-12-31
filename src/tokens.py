"""Design tokens for the LAIN theme family.

This file is the single source of truth for colour values.  The CSS builder
and the WCAG contrast checker both import it, so a colour can never drift
between the generated themes and the checks.
"""

VERSION = "1.2.0"
TRILIUM_TARGET = "0.109.x"
FONT_FILE = "lain-mono.woff2"
FONT_ROUTE = "/custom/fonts/lain-mono.woff2"

# ---------------------------------------------------------------------------
# Semantic tokens.  Every theme rule uses the --lain-* names below; only this
# table changes between Real World (light) and Wired (dark), which is what
# lets the Auto theme switch with a single prefers-color-scheme block.
# ---------------------------------------------------------------------------

REAL = {
    # surfaces
    "bg": "#F3F1EA",
    "bg-deep": "#DCD9CF",
    "bg-pane": "#E8E6DE",
    "bg-elevated": "#FBFAF6",
    "bg-menu": "#FBFAF6",
    "bg-input": "#F8F6F0",
    "bg-inset": "#E8E5DB",
    "bg-code": "#EAE7DD",
    "bg-hover": "rgba(28, 32, 34, 0.065)",
    "bg-active": "#DDD9CD",
    "bg-selected": "#D5DEDB",
    "bg-muted": "#ECE9E1",
    "bg-floating": "#FBFAF6",
    # text
    "fg": "#1C2022",
    "fg-strong": "#0E1112",
    "fg-muted": "#4F585A",
    "fg-faint": "#5F6869",
    "fg-on-red": "#FBFAF6",
    "fg-on-teal": "#FFFFFF",
    "fg-on-dark": "#FBFAF6",
    # lines
    "border": "#C9C6BA",
    "border-subtle": "#DBD8CD",
    "border-strong": "#7E7B70",
    # signal colours
    "red": "#B3261E",
    "red-hover": "#8F1D17",
    "red-soft": "rgba(179, 38, 30, 0.11)",
    "red-contrast": "#FBFAF6",
    "teal": "#0D6A6E",
    "teal-hover": "#095357",
    "teal-soft": "rgba(13, 106, 110, 0.12)",
    "amber": "#8A5A00",
    "amber-soft": "rgba(138, 90, 0, 0.12)",
    "amber-bg": "#F4E3B5",
    "blue": "#34558B",
    "blue-soft": "rgba(52, 85, 139, 0.11)",
    "violet": "#5C4185",
    "violet-soft": "rgba(92, 65, 133, 0.11)",
    "green": "#2E6B3F",
    "green-soft": "rgba(46, 107, 63, 0.12)",
    # selection and find
    "selection-bg": "#C7E0DB",
    "selection-fg": "#0E1112",
    "find-bg": "#F3D98B",
    "find-fg": "#1C2022",
    "find-current-bg": "#B3261E",
    "find-current-fg": "#FFFFFF",
    # syntax palette (all checked against --lain-bg-code)
    "syn-comment": "#5F6869",
    "syn-keyword": "#34558B",
    "syn-string": "#0D6A6E",
    "syn-number": "#8A5A00",
    "syn-function": "#5C4185",
    "syn-variable": "#1C2022",
    "syn-operator": "#4F585A",
    "syn-tag": "#34558B",
    "syn-attribute": "#8A5A00",
    "syn-property": "#34558B",
    "syn-builtin": "#0D6A6E",
    "syn-meta": "#5C4185",
    "syn-error": "#B3261E",
    # effects
    "shadow": "rgba(28, 32, 34, 0.2)",
    "shadow-soft": "rgba(28, 32, 34, 0.09)",
    "glow": "rgba(179, 38, 30, 0.28)",
    "glow-strong": "rgba(179, 38, 30, 0.5)",
    "scanline": "rgba(28, 32, 34, 0.07)",
    "scanline-gap": "rgba(255, 255, 255, 0.08)",
    "noise": "rgba(28, 32, 34, 0.055)",
    "crt-tint": "rgba(220, 217, 207, 0.0)",
    "ghost-a": "rgba(179, 38, 30, 0.55)",
    "ghost-b": "rgba(13, 106, 110, 0.55)",
    # mode metadata
    "color-scheme": "light",
    "mermaid": "default",
    "wordmark": '"REAL WORLD"',
    "mode-label": '"LAYER 00 // REAL WORLD"',
    "mode-jp": '"現実"',
    "empty-line": '"> present day ... present time"',
    "crt-title": '"REAL WORLD // CHANNEL 00"',
    # numeric effect controls
    "scanline-opacity": "0.6",
    "glow-opacity": "0.55",
    "header-weight": "600",
}

WIRED = {
    # surfaces
    "bg": "#0C1114",
    "bg-deep": "#070A0C",
    "bg-pane": "#11181D",
    "bg-elevated": "#172127",
    "bg-menu": "#131B20",
    "bg-input": "#0E1519",
    "bg-inset": "#090E11",
    "bg-code": "#090F12",
    "bg-hover": "rgba(217, 227, 223, 0.06)",
    "bg-active": "#1C2A30",
    "bg-selected": "#1B3337",
    "bg-muted": "#11191D",
    "bg-floating": "#172127",
    # text
    "fg": "#D9E3DF",
    "fg-strong": "#F2F7F5",
    "fg-muted": "#8A9B98",
    "fg-faint": "#7B8E8B",
    "fg-on-red": "#07100E",
    "fg-on-teal": "#07100E",
    "fg-on-dark": "#07100E",
    # lines
    "border": "#243138",
    "border-subtle": "#1A252A",
    "border-strong": "#64767D",
    # signal colours
    "red": "#FF5D5D",
    "red-hover": "#FF7B7B",
    "red-soft": "rgba(255, 93, 93, 0.13)",
    "red-contrast": "#07100E",
    "teal": "#5FE0C0",
    "teal-hover": "#7CEFD5",
    "teal-soft": "rgba(95, 224, 192, 0.12)",
    "amber": "#E5B45A",
    "amber-soft": "rgba(229, 180, 90, 0.12)",
    "amber-bg": "#2B2519",
    "blue": "#8AB4F8",
    "blue-soft": "rgba(138, 180, 248, 0.12)",
    "violet": "#C2A8FF",
    "violet-soft": "rgba(194, 168, 255, 0.12)",
    "green": "#7EDB9B",
    "green-soft": "rgba(126, 219, 155, 0.12)",
    # selection and find
    "selection-bg": "#1C4B45",
    "selection-fg": "#F2F7F5",
    "find-bg": "#4F411C",
    "find-fg": "#F2F7F5",
    "find-current-bg": "#FF5D5D",
    "find-current-fg": "#07100E",
    # syntax palette (all checked against --lain-bg-code)
    "syn-comment": "#7B8E8B",
    "syn-keyword": "#8AB4F8",
    "syn-string": "#5FE0C0",
    "syn-number": "#E5B45A",
    "syn-function": "#C2A8FF",
    "syn-variable": "#D9E3DF",
    "syn-operator": "#A9B8B5",
    "syn-tag": "#8AB4F8",
    "syn-attribute": "#E5B45A",
    "syn-property": "#8AB4F8",
    "syn-builtin": "#5FE0C0",
    "syn-meta": "#C2A8FF",
    "syn-error": "#FF5D5D",
    # effects
    "shadow": "rgba(0, 0, 0, 0.58)",
    "shadow-soft": "rgba(0, 0, 0, 0.3)",
    "glow": "rgba(95, 224, 192, 0.4)",
    "glow-strong": "rgba(95, 224, 192, 0.7)",
    "scanline": "rgba(217, 227, 223, 0.055)",
    "scanline-gap": "rgba(0, 0, 0, 0.3)",
    "noise": "rgba(217, 227, 223, 0.055)",
    "crt-tint": "rgba(0, 0, 0, 0.12)",
    "ghost-a": "rgba(255, 93, 93, 0.6)",
    "ghost-b": "rgba(95, 224, 192, 0.65)",
    # mode metadata
    "color-scheme": "dark",
    "mermaid": "dark",
    "wordmark": '"WIRED"',
    "mode-label": '"LAYER 01 // WIRED"',
    "mode-jp": '"ワイヤード"',
    "empty-line": '"> close the world, open the nExt"',
    "crt-title": '"WIRED // CHANNEL 01"',
    # numeric effect controls
    "scanline-opacity": "0.7",
    "glow-opacity": "0.8",
    "header-weight": "600",
}

# Accent palettes.  The accent drives links, primary actions, controls, tree
# wires, TOC highlights, code strings and (in Wired) the CRT glow and pane grid.
# Teal is the original palette; its IDs omit the suffix for backwards
# compatibility.  Other accents append their id to the theme ID and title.
ACCENTS = {
    "teal": {
        "title": "Teal",
        "real": {},
        "wired": {},
    },
    "green": {
        "title": "Green",
        "real": {
            "teal": "#2E6B3F",
            "teal-hover": "#245735",
            "teal-soft": "rgba(46, 107, 63, 0.12)",
            "fg-on-teal": "#FFFFFF",
            "selection-bg": "#CFE1D3",
            "bg-selected": "#D3DED5",
            "syn-string": "#2E6B3F",
            "syn-builtin": "#2E6B3F",
            "ghost-b": "rgba(46, 107, 63, 0.55)",
        },
        "wired": {
            "teal": "#7EDB9B",
            "teal-hover": "#9BE8B1",
            "teal-soft": "rgba(126, 219, 155, 0.12)",
            "fg-on-teal": "#07100E",
            "selection-bg": "#1C3E2A",
            "bg-selected": "#1A2F25",
            "syn-string": "#7EDB9B",
            "syn-builtin": "#7EDB9B",
            "glow": "rgba(126, 219, 155, 0.4)",
            "glow-strong": "rgba(126, 219, 155, 0.7)",
            "ghost-b": "rgba(126, 219, 155, 0.65)",
        },
    },
    "amber": {
        "title": "Amber",
        "real": {
            "teal": "#8A5A00",
            "teal-hover": "#6F4900",
            "teal-soft": "rgba(138, 90, 0, 0.12)",
            "fg-on-teal": "#FFFFFF",
            "selection-bg": "#E8D9B7",
            "bg-selected": "#DFD8C7",
            "syn-string": "#8A5A00",
            "syn-builtin": "#8A5A00",
            "ghost-b": "rgba(138, 90, 0, 0.55)",
        },
        "wired": {
            "teal": "#E5B45A",
            "teal-hover": "#F2CA7E",
            "teal-soft": "rgba(229, 180, 90, 0.12)",
            "fg-on-teal": "#07100E",
            "selection-bg": "#443819",
            "bg-selected": "#332B1B",
            "syn-string": "#E5B45A",
            "syn-builtin": "#E5B45A",
            "glow": "rgba(229, 180, 90, 0.4)",
            "glow-strong": "rgba(229, 180, 90, 0.7)",
            "ghost-b": "rgba(229, 180, 90, 0.65)",
        },
    },
    "violet": {
        "title": "Violet",
        "real": {
            "teal": "#5C4185",
            "teal-hover": "#49346A",
            "teal-soft": "rgba(92, 65, 133, 0.11)",
            "fg-on-teal": "#FFFFFF",
            "selection-bg": "#D8D0E7",
            "bg-selected": "#D9D4E2",
            "syn-string": "#5C4185",
            "syn-builtin": "#5C4185",
            "ghost-b": "rgba(92, 65, 133, 0.55)",
        },
        "wired": {
            "teal": "#C2A8FF",
            "teal-hover": "#D6C4FF",
            "teal-soft": "rgba(194, 168, 255, 0.12)",
            "fg-on-teal": "#07100E",
            "selection-bg": "#342A50",
            "bg-selected": "#2B2540",
            "syn-string": "#C2A8FF",
            "syn-builtin": "#C2A8FF",
            "glow": "rgba(194, 168, 255, 0.4)",
            "glow-strong": "rgba(194, 168, 255, 0.7)",
            "ghost-b": "rgba(194, 168, 255, 0.65)",
        },
    },
}

# Structural theme matrix.  IDs are stable: they are the #appTheme value stored
# by Trilium and referenced in the documentation.  Accent variants append the
# accent id to both the ID and the displayed title (except the original Teal
# variants, which keep their v1.1 IDs).
BASE_THEMES = [
    {
        "id": "lain-real-balanced",
        "title": "LAIN // Real World — Balanced",
        "mode": "real",
        "intensity": "balanced",
        "base": "next-light",
        "fixed": True,
    },
    {
        "id": "lain-wired-balanced",
        "title": "LAIN // Wired — Balanced",
        "mode": "wired",
        "intensity": "balanced",
        "base": "next-dark",
        "fixed": True,
    },
    {
        "id": "lain-real-crt",
        "title": "LAIN // Real World — CRT",
        "mode": "real",
        "intensity": "crt",
        "base": "next-light",
        "fixed": True,
    },
    {
        "id": "lain-wired-crt",
        "title": "LAIN // Wired — CRT",
        "mode": "wired",
        "intensity": "crt",
        "base": "next-dark",
        "fixed": True,
    },
    {
        "id": "lain-auto-balanced",
        "title": "LAIN // Auto — Balanced",
        "mode": "auto",
        "intensity": "balanced",
        "base": "next",
        "fixed": False,
    },
    {
        "id": "lain-auto-crt",
        "title": "LAIN // Auto — CRT",
        "mode": "auto",
        "intensity": "crt",
        "base": "next",
        "fixed": False,
    },
]

THEMES = []
for _accent_id, _accent in ACCENTS.items():
    for _base in BASE_THEMES:
        _theme = dict(_base)
        _theme["accent"] = _accent_id
        if _accent_id != "teal":
            _theme["id"] = f"{_base['id']}-{_accent_id}"
            _theme["title"] = f"{_base['title']} — {_accent['title']}"
        THEMES.append(_theme)

# Contrast pairs checked by scripts/check_contrast.py.
# Each tuple: (foreground token, background token, minimum ratio, label).
# "fg" values may also be composite over a background; the checker handles
# plain hex values and rgba-composited tokens for the listed pairs below.
CONTRAST_PAIRS = [
    ("fg", "bg", 4.5, "body text / editor"),
    ("fg", "bg-pane", 4.5, "text / tree"),
    ("fg", "bg-elevated", 4.5, "text / raised surface"),
    ("fg", "bg-menu", 4.5, "text / menu"),
    ("fg", "bg-hover", 4.5, "text / hover tint"),
    ("fg", "bg-active", 4.5, "text / active row"),
    ("fg", "bg-selected", 4.5, "text / selected row"),
    ("fg", "bg-input", 4.5, "text / input"),
    ("fg-strong", "bg", 4.5, "strong text / editor"),
    ("fg-muted", "bg", 4.5, "muted text / editor"),
    ("fg-muted", "bg-pane", 4.5, "muted text / tree"),
    ("fg-muted", "bg-deep", 4.5, "muted text / launcher"),
    ("fg-muted", "bg-elevated", 4.5, "muted text / raised surface"),
    ("fg-muted", "bg-active", 4.5, "muted text / active row"),
    ("fg-faint", "bg", 4.5, "faint text / editor"),
    ("fg-faint", "bg-code", 4.5, "faint text / code surface"),
    ("red", "bg", 4.5, "signal red / editor"),
    ("red", "bg-pane", 4.5, "signal red / tree"),
    ("red", "bg-elevated", 4.5, "signal red / raised surface"),
    ("fg-on-red", "red", 4.5, "label on signal red"),
    ("teal", "bg", 4.5, "wired teal / editor"),
    ("teal", "bg-elevated", 4.5, "wired teal / raised surface"),
    ("fg-on-teal", "teal", 4.5, "label on wired teal"),
    ("amber", "bg", 4.5, "amber / editor"),
    ("blue", "bg", 4.5, "blue / editor"),
    ("violet", "bg", 4.5, "violet / editor"),
    ("green", "bg", 4.5, "green / editor"),
    ("selection-fg", "selection-bg", 4.5, "selected text"),
    ("find-fg", "find-bg", 4.5, "find highlight"),
    ("find-current-fg", "find-current-bg", 4.5, "current find highlight"),
    # control boundaries (3:1)
    ("border-strong", "bg", 3.0, "control border / editor"),
    ("border-strong", "bg-elevated", 3.0, "control border / raised surface"),
    ("border-strong", "bg-input", 3.0, "control border / input"),
    # focus ring
    ("focus", "bg", 3.0, "focus ring / editor"),
    ("focus", "bg-elevated", 3.0, "focus ring / raised surface"),
    # syntax (checked against code surface)
    ("syn-comment", "bg-code", 4.5, "syntax comment"),
    ("syn-keyword", "bg-code", 4.5, "syntax keyword"),
    ("syn-string", "bg-code", 4.5, "syntax string"),
    ("syn-number", "bg-code", 4.5, "syntax number"),
    ("syn-function", "bg-code", 4.5, "syntax function"),
    ("syn-variable", "bg-code", 4.5, "syntax variable"),
    ("syn-operator", "bg-code", 4.5, "syntax operator"),
    ("syn-tag", "bg-code", 4.5, "syntax tag"),
    ("syn-attribute", "bg-code", 4.5, "syntax attribute"),
    ("syn-property", "bg-code", 4.5, "syntax property"),
    ("syn-builtin", "bg-code", 4.5, "syntax builtin"),
    ("syn-meta", "bg-code", 4.5, "syntax meta"),
    ("syn-error", "bg-code", 4.5, "syntax error"),
]

# Extra legacy/derived variables that are not in the dictionaries above but
# are used by the contrast checker or CSS templates.
def full_tokens(mode: str, accent: str = "teal") -> dict:
    if accent not in ACCENTS:
        raise KeyError(f"unknown accent: {accent}")
    base = dict(REAL if mode == "real" else WIRED)
    base.update(ACCENTS[accent][mode])
    base["focus"] = base["red"]
    base["focus-soft"] = base["red-soft"]
    return base


def all_mode_tokens(accent: str = "teal") -> dict:
    return {"real": full_tokens("real", accent), "wired": full_tokens("wired", accent)}
