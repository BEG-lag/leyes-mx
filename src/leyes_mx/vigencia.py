"""Is the text in force? What the Cámara and the transitorios say about it.

Being published is not being in force. Three things can be read in the text itself:

* what the Cámara writes before the articles: the SCJN invalidated the whole law, the law
  was abrogated, or there is a note about its validity;
* "TEXTO VIGENTE a partir del 01/01/2027";
* the transitorio of a decree that gives a fixed date: "entrará en vigor el 1 de enero de 2027".

Only fixed dates count. "A los ciento ochenta días naturales" needs a computation, and that is
for a lawyer. verifica-citas reads the transitorios with the same rule (``entradas_en_vigor``).
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date

MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
_LONG_DATE = r"(\d{1,2})[º°o]?\.?\s+de\s+([a-z]+)\s+del?\s+(\d{4})"
_PUBLISHED = re.compile(
    r"^\*?Publicad[oa]\s+en\s+el\s+Diario\s+Oficial\s+de\s+la\s+Federación\s+el\s+" + _LONG_DATE,
    re.IGNORECASE | re.MULTILINE,
)
_IN_FORCE = re.compile(
    r"(?:presente|este)\s+(?:Decreto|Acuerdo)\b[^.\n]{0,120}?entrará\s+en\s+vigor\s+"
    r"(?:el|a\s+partir\s+del?)\s+(?:día\s+)?" + _LONG_DATE,
    re.IGNORECASE,
)
_HEADER_IN_FORCE = re.compile(r"^TEXTO VIGENTE a partir del (\d{1,2})[/-](\d{1,2})[/-](\d{4})", re.MULTILINE)
_FISCAL_YEAR = re.compile(r"\bpara el ejercicio fiscal (?:de )?(\d{4})$", re.IGNORECASE)

_INVALID = re.compile(
    r"^.*(?:invalidez\s+total\s+de\s+est[ae]|invalidez\s+del\s+Decreto\s[^\n]{0,40}?que\s+expidi[óo]\s+est[ae]).*$",
    re.IGNORECASE | re.MULTILINE,
)
_ABROGATED = re.compile(r"^\*?((?:Ley|C[óo]digo)\s+Abrogad[oa]\b.*?)\*?$", re.MULTILINE)
_NOTE = re.compile(
    r"^>\s*(Notas?\s+(?:de|sobre|con\s+relaci[óo]n\s+a|relativas?\s+a)\s+la\s+(?:vigencia|entrada\s+en\s+vigor)"
    r"\b[^\n]*?\bde(?:l\s+presente)?\s*(?:est[ea]|presente)?\s*(?:Reglamento|Estatuto|C[óo]digo|Ley)\b[^:\n]*)",
    re.IGNORECASE | re.MULTILINE,
)
_NOTIFIED = re.compile(r"notificad[ao][^\n]{0,80}?(\d\d)-(\d\d)-(\d{4})", re.IGNORECASE)
_PUBLISHED_SHORT = re.compile(r"\bDOF\s+(\d\d)-(\d\d)-(\d{4})")
_PUBLISHED_LONG = re.compile(r"Diario\s+Oficial\s+de\s+la\s+Federación\s+el\s+" + _LONG_DATE, re.IGNORECASE)


def long_date(day: str, month: str, year: str) -> date | None:
    """``("1", "enero", "2027")`` -> 2027-01-01, or None if there is no such day."""
    try:
        return date(int(year), MONTHS.index(month.lower()) + 1, int(day))
    except ValueError:
        return None


@dataclass
class Status:
    """What is said of the whole law."""

    kind: str  # invalidada | abrogada | nota
    note: str  # in the words of the Cámara
    since: date | None = None


@dataclass
class InForce:
    """When the text of a version is in force, if it is not since its publication."""

    since: date | None = None
    until: date | None = None
    deferred: dict[date, date] = field(default_factory=dict)  # only some of its decrees: DOF -> in force


def law_status(markdown: str) -> Status | None:
    head = re.split(r"^##+ ", markdown, maxsplit=1, flags=re.MULTILINE)[0][:6000]
    if re.search(r"recupera\s+(?:su\s+)?vigencia", head, re.IGNORECASE):
        return None  # LGSMIME: the decree that abrogated it was invalidated
    if m := _INVALID.search(head):
        note = m[0].strip(" *")
        rest = head[m.end() :].lstrip("\n").split("\n", 1)[0]
        if note.endswith(","):  # the sentence goes on in the next line (LSInt)
            note = f"{note} {rest}"
        # The day it was notified, which can be a few lines below, is when it takes effect.
        days = [date(int(y), int(mth), int(d)) for d, mth, y in _NOTIFIED.findall(head, m.start())]
        if not days:
            days = [d for x in _PUBLISHED_LONG.findall(note) if (d := long_date(*x))]
        if not days:
            days = [date(int(y), int(mth), int(d)) for d, mth, y in _PUBLISHED_SHORT.findall(note)]
        return Status("invalidada", note, min(days, default=None))
    if m := _ABROGATED.search(head):
        # "Código Abrogado, en un plazo que no exceda del 1o. de abril de 2027": not yet everywhere.
        return Status("nota" if "plazo" in m[1] else "abrogada", m[1].strip())
    if m := _NOTE.search(head):
        return Status("nota", re.sub(r"\s+", " ", m[1]).strip())
    return None


def entries_into_force(markdown: str) -> dict[date, date | None]:
    """DOF date of each reform decree -> fixed date on which it is in force, None if it gives none."""
    found: dict[date, date | None] = {}
    marks = list(_PUBLISHED.finditer(markdown))
    for i, m in enumerate(marks):
        published = long_date(*m.groups())
        if published is None:
            continue
        end = marks[i + 1].start() if i + 1 < len(marks) else len(markdown)
        v = _IN_FORCE.search(markdown, m.end(), end)
        entry = long_date(*v.groups()) if v else None
        if entry is not None and entry <= published:
            entry = None
        # Two decrees of the same day: deferred only if both are.
        if published in found and (found[published] is None or entry is None):
            entry = None
        found[published] = entry
    return found


def in_force(
    markdown: str, title: str, after: date | None, until: date | None, decrees: Iterable[date] = ()
) -> InForce | None:
    """When the version that carries the decrees of ``(after, until]`` is in force.

    ``after`` is the DOF date of the version before, None if there is none.
    """
    result = InForce()
    if m := _HEADER_IN_FORCE.search(markdown[:3000]):
        result.since = date(int(m[3]), int(m[2]), int(m[1]))
    if m := _FISCAL_YEAR.search(title.strip()):
        result.until = date(int(m[1]), 12, 31)
    if after is not None and until is not None:
        entries = entries_into_force(markdown)
        days = {d for d in [*entries, *decrees] if after < d <= until}
        late = {d: e for d in sorted(days) if (e := entries.get(d)) and e > until}
        if late and len(late) == len(days):
            result.since = max(late.values())
        elif late:
            result.deferred = late
    return result if result.since or result.until or result.deferred else None
