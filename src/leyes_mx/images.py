"""Pictures inside a ``.doc``: which one it is, and its transcription if there is one.

Some tariffs, tables and formulas of the law are pictures in the Cámara's documents. Each
picture is identified by a key: the start of the SHA-256 of its bytes, plus the crop when
only a part of it is shown (the LISR decree of 18-11-2015 shows the same picture twice, once
per table). ``transcripciones/*.md`` holds the text of the pictures transcribed by hand,
by key. If the Cámara replaces a picture its key changes, the transcription no longer
applies and the visible mark comes back: an old tariff can never pass for the new one.
"""

from __future__ import annotations

import hashlib
import re
import struct
import zlib
from dataclasses import dataclass, field
from functools import cache
from importlib import resources

KEY_LENGTH = 16

_BLIP_FIRST, _BLIP_LAST = 0xF018, 0xF117
_METAFILES = (0xF01A, 0xF01B, 0xF01C)  # EMF, WMF, PICT: deflated, with a 34-byte header
_TWO_UIDS = {0x3D5, 0x217, 0x543, 0x6E1, 0x46B, 0x6E3, 0x6E5, 0x7A9}
_BSE, _FOPT = 0xF007, 0xF00B
_CROP_FIRST, _CROP_LAST = 0x0100, 0x0103  # top, bottom, left, right (16.16 fixed point)
_MM_SHAPEFILE = 0x66


@dataclass
class Picture:
    data: bytes | None = None
    crop: dict[int, int] = field(default_factory=dict)

    @property
    def key(self) -> str | None:
        if self.data is None:
            return None
        key = hashlib.sha256(self.data).hexdigest()[:KEY_LENGTH]
        # Percent of each side: enough to tell two crops apart, immune to rounding.
        sides = [round(self.crop.get(p, 0) * 100 / 65536) for p in range(_CROP_FIRST, _CROP_LAST + 1)]
        return key + ("-" + "-".join(str(max(0, s)) for s in sides) if any(s > 0 for s in sides) else "")


def _walk(buf: bytes, pic: Picture) -> None:
    pos = 0
    while pos + 8 <= len(buf):
        ver_inst, kind, length = struct.unpack_from("<HHI", buf, pos)
        body = buf[pos + 8 : pos + 8 + length]
        pos += 8 + length
        if _BLIP_FIRST <= kind <= _BLIP_LAST:
            if pic.data is not None:
                continue
            uids = 32 if ver_inst >> 4 in _TWO_UIDS else 16
            if kind in _METAFILES:
                deflated = body[uids + 32] == 0
                raw = body[uids + 34 :]
                pic.data = zlib.decompress(raw) if deflated else raw
            else:
                pic.data = body[uids + 1 :]
        elif kind == _BSE:
            _walk(body[36 + body[33] :], pic)
        elif kind == _FOPT:
            for i in range(ver_inst >> 4):
                opid, value = struct.unpack_from("<Hi", body, 6 * i)
                if _CROP_FIRST <= opid & 0x3FFF <= _CROP_LAST:
                    pic.crop[opid & 0x3FFF] = value
        elif ver_inst & 0xF == 0xF:
            _walk(body, pic)


def read_picture(data_stream: bytes, offset: int) -> Picture:
    """The picture whose PICF starts at ``offset`` of the ``Data`` stream ([MS-DOC] 2.9.190)."""
    pic = Picture()
    try:
        lcb, header, mapping = struct.unpack_from("<IHH", data_stream, offset)
        start = offset + header
        if mapping == _MM_SHAPEFILE:
            start += 1 + data_stream[start]  # name of the linked file
        _walk(data_stream[start : offset + lcb], pic)
    except (IndexError, struct.error, zlib.error):
        return Picture()
    return pic


# --------------------------------------------------------------------------
# Transcriptions
# --------------------------------------------------------------------------

TRANSCRIPTION_NOTE = "*Transcripción de la imagen que el documento original trae en este lugar.*"


@dataclass(frozen=True)
class Transcription:
    name: str
    keys: tuple[str, ...]
    text: str

    @property
    def blank(self) -> bool:
        """An empty object of the .doc: there is nothing to read in it."""
        return not self.text

    @property
    def inline(self) -> bool:
        return "\n" not in self.text

    def block(self, key: str) -> str:
        return f"<!-- imagen:{key} -->\n\n{TRANSCRIPTION_NOTE}\n\n{self.text}\n\n<!-- /imagen -->"

    def within(self, key: str) -> str:
        return f"<!-- imagen:{key} -->{self.text}<!-- /imagen -->"


_FRONT = re.compile(r"\A---\n(?P<front>.*?)\n---\n(?P<body>.*)\Z", re.DOTALL)


def parse_transcription(name: str, source: str) -> Transcription:
    m = _FRONT.match(source)
    if not m:
        raise ValueError(f"{name}: no front matter")
    keys = re.search(r"^imagen:\s*(.+)$", m["front"], re.MULTILINE)
    blank = re.search(r"^en_blanco:\s*sí\s*$", m["front"], re.MULTILINE)
    if not keys or bool(m["body"].strip()) == bool(blank):
        raise ValueError(f"{name}: needs 'imagen:' and a text (or 'en_blanco: sí' and none)")
    return Transcription(name, tuple(k.strip() for k in keys[1].split(",")), m["body"].strip())


@cache
def transcriptions() -> dict[str, Transcription]:
    found: dict[str, Transcription] = {}
    folder = resources.files("leyes_mx") / "transcripciones"
    for entry in sorted(folder.iterdir(), key=lambda e: e.name):
        if not entry.name.endswith(".md") or entry.name == "README.md":
            continue
        t = parse_transcription(entry.name, entry.read_text("utf-8"))
        for key in t.keys:
            if key in found:
                raise ValueError(f"{entry.name}: {key} is already in {found[key].name}")
            found[key] = t
    return found
