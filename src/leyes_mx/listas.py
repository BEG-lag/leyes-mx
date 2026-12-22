"""Paragraphs that Word numbers by itself.

In some documents of the Cámara the fractions ("I.", "II.") or the items ("a)") are a Word
list: the number is not in the text, it is computed when the document is shown. Reglamento de
la Ley Federal de Juegos y Sorteos, art. 20: without this its four fractions have no number.

The definition of the lists is in the table stream ([MS-DOC] 2.9.131 ``LSTF``, 2.9.150 ``LVL``,
2.9.132 ``LFO``), and a paragraph refers to one of them directly or through its style.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

_FIB_RGFCLCB = 0x9A
_IDX_STSHF, _IDX_PLF_LST, _IDX_PLF_LFO = 1, 73, 74
_SPRM_P_ILVL, _SPRM_P_ILFO = 0x260A, 0x460B
_LEVELS = 9
_ARABIC, _UPPER_ROMAN, _LOWER_ROMAN, _UPPER_LETTER, _LOWER_LETTER = range(5)
_ORDINAL, _LEADING_ZERO, _BULLET, _NONE = 5, 22, 23, 255


def _u16(buf: bytes, off: int) -> int:
    return struct.unpack_from("<H", buf, off)[0]


def _u32(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


@dataclass
class _Level:
    start: int
    kind: int  # number format
    text: str  # "\x00." is "the number of level 0 and a period"
    restarts: bool = True
    legal: bool = False  # the numbers of the levels above in arabic


@dataclass
class _Override:
    start: int | None = None
    level: _Level | None = None


@dataclass
class ListTables:
    levels: dict[int, list[_Level]] = field(default_factory=dict)  # by list
    formats: list[tuple[int, dict[int, _Override]]] = field(default_factory=list)  # by ``ilfo``
    styles: dict[int, tuple[int | None, int | None]] = field(default_factory=dict)

    def counters(self) -> Counters:
        return Counters(self)


def roman(n: int) -> str:
    out = ""
    for value, sign in zip(
        (1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1),
        ("M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"),
        strict=True,
    ):
        times, n = divmod(n, value)
        out += sign * times
    return out


def format_number(n: int, kind: int) -> str:
    if n < 1 and kind in (_UPPER_ROMAN, _LOWER_ROMAN, _UPPER_LETTER, _LOWER_LETTER):
        return ""
    if kind == _UPPER_ROMAN:
        return roman(n)
    if kind == _LOWER_ROMAN:
        return roman(n).lower()
    if kind in (_UPPER_LETTER, _LOWER_LETTER):
        letter = chr(ord("a") + (n - 1) % 26) * ((n - 1) // 26 + 1)
        return letter.upper() if kind == _UPPER_LETTER else letter
    if kind == _LEADING_ZERO:
        return f"{n:02d}"
    if kind in (_BULLET, _NONE):
        return ""
    return f"{n}o" if kind == _ORDINAL else str(n)


class Counters:
    """The numbers of the lists as the document goes on."""

    def __init__(self, tables: ListTables) -> None:
        self._tables = tables
        self._values: dict[int, list[int | None]] = {}
        self._seen: set[tuple[int, int]] = set()  # restarts already applied

    def next(self, style: int, ilfo: int | None, level: int | None) -> str:
        """Label of the next paragraph of that list, "" if it has none."""
        of_style = self._tables.styles.get(style, (None, None))
        ilfo = of_style[0] if ilfo is None else ilfo
        level = (of_style[1] if level is None else level) or 0
        if not ilfo or ilfo > len(self._tables.formats) or level >= _LEVELS:
            return ""  # no list, or 0xF801: numbers of Word 95, which are in the text
        list_id, overrides = self._tables.formats[ilfo - 1]
        levels = self._tables.levels.get(list_id)
        if not levels:
            return ""

        def of(n: int) -> _Level:
            own = overrides.get(n)
            return own.level if own and own.level else levels[min(n, len(levels) - 1)]

        values = self._values.setdefault(list_id, [None] * _LEVELS)
        own = overrides.get(level)
        if own and own.start is not None and (ilfo, level) not in self._seen:
            self._seen.add((ilfo, level))
            values[level] = own.start
        else:
            values[level] = of(level).start if values[level] is None else values[level] + 1
        for below in range(level + 1, _LEVELS):
            if of(below).restarts:
                values[below] = None
        this = of(level)
        if this.kind == _BULLET:
            return "•" if this.text.strip() else ""
        label = ""
        for ch in this.text:
            n = ord(ch)
            if n >= _LEVELS:
                label += ch
                continue
            value = values[n] if values[n] is not None else of(n).start
            kind = of(n).kind
            label += format_number(value, _ARABIC if this.legal and n < level and kind != _NONE else kind)
        return label.strip()


def _read_level(buf: bytes, pos: int) -> tuple[_Level, int]:
    start, kind, flags = _u32(buf, pos), buf[pos + 4], buf[pos + 5]
    chpx, papx = buf[pos + 24], buf[pos + 25]
    pos += 28 + papx + chpx
    size = _u16(buf, pos)
    text = buf[pos + 2 : pos + 2 + 2 * size].decode("utf-16-le", errors="replace")
    return _Level(start, kind, text, not flags & 0x08, bool(flags & 0x04)), pos + 2 + 2 * size


def _read_levels(table: bytes, fc: int, lcb: int) -> dict[int, list[_Level]]:
    if not lcb:
        return {}
    count, pos = _u16(table, fc), fc + 2
    heads = [(_u32(table, pos + 28 * i), table[pos + 28 * i + 26]) for i in range(count)]
    pos += 28 * count  # the levels come right after, outside of ``lcb``
    levels: dict[int, list[_Level]] = {}
    for list_id, flags in heads:
        levels[list_id] = []
        for _ in range(1 if flags & 1 else _LEVELS):
            level, pos = _read_level(table, pos)
            levels[list_id].append(level)
    return levels


def _read_formats(table: bytes, fc: int, lcb: int) -> list[tuple[int, dict[int, _Override]]]:
    if not lcb:
        return []
    count, pos = _u32(table, fc), fc + 4
    heads = [(_u32(table, pos + 16 * i), table[pos + 16 * i + 12]) for i in range(count)]
    pos += 16 * count
    formats = []
    for list_id, n_overrides in heads:
        pos += 4
        overrides = {}
        for _ in range(n_overrides):
            start, flags = _u32(table, pos), _u32(table, pos + 4)
            pos += 8
            own = _Override(start=start if flags & 0x10 else None)
            if flags & 0x20:
                own.level, pos = _read_level(table, pos)
                if flags & 0x10:
                    own.start = own.level.start
            overrides[flags & 0x0F] = own
        formats.append((list_id, overrides))
    return formats


def _read_styles(table: bytes, fc: int, lcb: int) -> dict[int, tuple[int | None, int | None]]:
    """List and level of each paragraph style, with what it inherits."""
    from .doc import sprms

    if lcb < 6:
        return {}
    header = _u16(table, fc)
    count, base_size = _u16(table, fc + 2), _u16(table, fc + 4)
    pos, end = fc + 2 + header, fc + lcb
    own: dict[int, tuple[int, int | None, int | None]] = {}
    for style in range(count):
        if pos + 2 > end:
            break
        size = _u16(table, pos)
        std = table[pos + 2 : pos + 2 + size]
        pos += 2 + size
        if size < base_size or _u16(std, 2) & 0x0F != 1:  # not a paragraph style
            continue
        based_on = _u16(std, 2) >> 4
        at = base_size + 2 + 2 * _u16(std, base_size) + 2
        upx = _u16(std, at) if at + 2 <= len(std) else 0
        ilfo = level = None
        grpprl = std[at + 4 : at + 2 + upx]
        for sprm, operand in sprms(grpprl):
            if sprm == _SPRM_P_ILVL:
                level = grpprl[operand]
            elif sprm == _SPRM_P_ILFO:
                ilfo = _u16(grpprl, operand)
        own[style] = (based_on, ilfo, level)

    def resolve(style: int, depth: int = 0) -> tuple[int | None, int | None]:
        if style not in own or depth > 20:
            return None, None
        based_on, ilfo, level = own[style]
        if ilfo is not None and level is not None:
            return ilfo, level
        above = resolve(based_on, depth + 1)
        return (above[0] if ilfo is None else ilfo), (above[1] if level is None else level)

    return {style: resolve(style) for style in own}


def read_lists(word: bytes, table: bytes) -> ListTables:
    def part(index: int) -> tuple[int, int]:
        at = _FIB_RGFCLCB + 8 * index
        return _u32(word, at), _u32(word, at + 4)

    try:
        levels = _read_levels(table, *part(_IDX_PLF_LST))
        formats = _read_formats(table, *part(_IDX_PLF_LFO))
        return ListTables(levels, formats, _read_styles(table, *part(_IDX_STSHF)))
    except (IndexError, struct.error):
        return ListTables()
