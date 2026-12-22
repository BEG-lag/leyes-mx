"""Characters typed with "Insert symbol" or with a SYMBOL field.

Word keeps them apart from the text, as a font and a code: "Δ9" in the list of psychotropic
substances of the Ley General de Salud is a "D" of the Symbol font. Here they become the
character that is seen in the printed document.
"""

from __future__ import annotations

import re

# Adobe Symbol encoding, only what is not the same as in ASCII.
_SYMBOL_FONT = {
    **dict(zip(b"ABGDEZHQIKLMNXOPRSTUFCYW", "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", strict=True)),
    **dict(zip(b"abgdezhqiklmnxoprstufcyw", "αβγδεζηθικλμνξοπρστυφχψω", strict=True)),
    0x22: "∀",
    0x24: "∃",
    0x27: "∋",
    0x2A: "∗",
    0x2D: "−",
    0x40: "≅",
    0x4A: "ϑ",
    0x56: "ς",
    0x5C: "∴",
    0x5E: "⊥",
    0x6A: "ϕ",
    0x76: "ϖ",
    0x7E: "∼",
    0xA0: "€",
    0xA1: "ϒ",
    0xA2: "′",
    0xA3: "≤",
    0xA4: "⁄",
    0xA5: "∞",
    0xA6: "ƒ",
    0xA7: "♣",
    0xA8: "♦",
    0xA9: "♥",
    0xAA: "♠",
    0xAB: "↔",
    0xAC: "←",
    0xAD: "↑",
    0xAE: "→",
    0xAF: "↓",
    0xB0: "°",
    0xB1: "±",
    0xB2: "″",
    0xB3: "≥",
    0xB4: "×",
    0xB5: "∝",
    0xB6: "∂",
    0xB7: "•",
    0xB8: "÷",
    0xB9: "≠",
    0xBA: "≡",
    0xBB: "≈",
    0xBC: "…",
    0xC5: "⊕",
    0xC4: "⊗",
    0xC7: "∩",
    0xC8: "∪",
    0xCE: "∈",
    0xD0: "∠",
    0xD1: "∇",
    0xD2: "®",
    0xD3: "©",
    0xD5: "∏",
    0xD6: "√",
    0xD7: "⋅",
    0xD8: "¬",
    0xD9: "∧",
    0xDA: "∨",
    0xE5: "∑",
    0xF2: "∫",
}
_FIELD_RE = re.compile(
    r'^\s*(?:SYMBOL|S[IÍ]MBOLO)\s+(\d+)(?:.*?\\f\s*"?(?P<font>[^"\\]+?)\s*(?:"|\\|$))?', re.IGNORECASE
)


def symbol(font: str, code: int) -> str:
    """What the character ``code`` of ``font`` looks like."""
    low = code - 0xF000 if 0xF000 <= code <= 0xF0FF else code
    name = font.casefold()
    if name == "symbol":
        return _SYMBOL_FONT.get(low) or chr(low)
    if name.startswith(("wingdings", "webdings", "zapfdingbats")):
        return "•"  # drawings used as bullets
    return bytes([low]).decode("cp1252", errors="replace") if low < 256 else chr(code)


def field_symbol(code: str) -> str | None:
    """The character of a ``SYMBOL 97 \\f "Symbol"`` field, or None if it is another field."""
    m = _FIELD_RE.match(code)
    return symbol(m["font"] or "", int(m[1])) if m else None
