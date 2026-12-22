"""Parsers for the Cámara de Diputados "LeyesBiblio" pages.

* ``index.htm`` lists every federal law in force, with its DOF publication
  date, the date of its last reform and links to the consolidated text.
* ``regla.htm`` lists the regulations of those laws; each row already has the date and
  the link of every reform, so regulations have no page of their own.
* ``ref/<abbr>.htm`` lists, for one law, the original publication and every
  reform decree with its DOF date and a link to the decree.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import date
from urllib.parse import urljoin

from bs4 import BeautifulSoup

BASE_URL = "https://www.diputados.gob.mx/LeyesBiblio/"
INDEX_URL = urljoin(BASE_URL, "index.htm")
REGULATIONS_URL = urljoin(BASE_URL, "regla.htm")

_DATE_SLASH = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
_DATE_DASH = re.compile(r"(\d{1,2})-(\d{1,2})-(\d{4})")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()


def parse_date(text: str) -> date | None:
    """Parse ``dd/mm/yyyy`` or ``dd-mm-yyyy`` (the formats LeyesBiblio uses)."""
    m = _DATE_SLASH.search(text) or _DATE_DASH.search(text)
    if not m:
        return None
    d, mth, y = (int(g) for g in m.groups())
    return date(y, mth, d)


def decode_html(data: bytes) -> str:
    """LeyesBiblio pages are served as ISO-8859-1 (really cp1252)."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


@dataclass
class IndexEntry:
    number: int
    name: str
    ref_url: str | None
    published: date | None
    last_reform: date | None
    doc_url: str | None
    pdf_url: str | None
    key: str | None = None  # regulations: the name of their file, without the date
    reforms: ReformHistory | None = None  # regulations: read from the same row
    abrogated: date | None = None  # last year's budget, still on the page

    @property
    def abbr(self) -> str | None:
        """Abbreviation taken from the reform page name, e.g. ``ref/lft.htm``."""
        if self.key:
            return self.key.upper()
        if not self.ref_url:
            return None
        return self.ref_url.rsplit("/", 1)[-1].removesuffix(".htm").upper()


def parse_index(html: str, base_url: str = INDEX_URL) -> list[IndexEntry]:
    soup = BeautifulSoup(html, "html.parser")
    entries: dict[str, IndexEntry] = {}
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 4:
            continue
        number_text = _clean(tds[0].get_text())
        # "061A": the Ley de Ingresos of this year, once the one of the next is published. An
        # "A" with no number is an abrogated law.
        if not re.fullmatch(r"\d+[A-Z]?", number_text):
            continue
        name_cell = tds[1]
        link = name_cell.find("a")
        name = _clean(link.get_text()) if link else ""
        if not name:
            continue
        published = parse_date(name_cell.get_text())
        reform_text = _clean(tds[2].get_text())
        last_reform = parse_date(reform_text)
        abrogated = None
        if m := re.search(r"\babrogad[oa] el (\d{1,2}/\d{1,2}/\d{4})", _clean(name_cell.get_text(" "))):
            # The date in the column of the reforms is that of the decree that abrogates it.
            abrogated, last_reform = parse_date(m[1]), None
        doc_url = pdf_url = None
        for a in tds[3].find_all("a"):
            href = a.get("href") or ""
            if href.lower().startswith("doc/") and href.lower().endswith(".doc"):
                doc_url = urljoin(base_url, href)
            elif href.lower().startswith("pdf/"):
                pdf_url = urljoin(base_url, href)
        entries.setdefault(
            number_text,
            IndexEntry(
                number=int(re.sub(r"\D", "", number_text)),
                name=name,
                ref_url=urljoin(base_url, link["href"]) if link and link.get("href") else None,
                published=published,
                last_reform=last_reform,
                doc_url=doc_url,
                pdf_url=pdf_url,
                abrogated=abrogated,
            ),
        )
    return [entries[k] for k in sorted(entries, key=lambda k: (int(re.sub(r"\D", "", k)), k))]


@dataclass
class Decree:
    number: int
    title: str
    dof_date: date
    pdf_url: str | None = None
    doc_url: str | None = None
    kind: str | None = None  # "cantidades": it only updates amounts, it is not a reform

    def to_json(self) -> dict:
        data = {k: v for k, v in asdict(self).items() if k != "kind" or v}
        data["dof_date"] = self.dof_date.isoformat()
        return data


@dataclass
class ReformHistory:
    ref_url: str
    original_date: date | None = None
    original_url: str | None = None
    errata: list[tuple[date, str | None]] = field(default_factory=list)
    decrees: list[Decree] = field(default_factory=list)

    def to_json(self) -> dict:
        return {
            "ref_url": self.ref_url,
            "original": {
                "dof_date": self.original_date.isoformat() if self.original_date else None,
                "url": self.original_url,
            },
            "errata": [{"dof_date": d.isoformat(), "url": u} for d, u in self.errata],
            "decrees": [d.to_json() for d in sorted(self.decrees, key=lambda d: d.number)],
        }

    def reform_days(self) -> list[date]:
        """DOF dates of the reforms, without the updates of amounts."""
        return [d.dof_date for d in self.decrees if d.kind != AMOUNTS]

    def decrees_on(self, day: date) -> list[Decree]:
        return [d for d in self.decrees if d.dof_date == day]

    def decrees_between(self, after: date | None, until: date) -> list[Decree]:
        """Decrees published in the half-open interval (after, until]."""
        return sorted(
            (d for d in self.decrees if (after is None or d.dof_date > after) and d.dof_date <= until),
            key=lambda d: (d.dof_date, d.number),
        )


# Some pages have a stray <span> between two cells or rows. The HTML parser nests the
# rest of the table inside it and the decrees are lost (LISF, LFGR, LANSI and others).
_STRAY_INLINE_RE = re.compile(
    r"(</td>|</tr>|<tr\b[^>]*>|<table\b[^>]*>)((?:\s*</?(?:span|font|b|strong|p|div)\b[^>]*>)+)(?=\s*<(?:td|tr|/tr|/table)\b)",
    re.IGNORECASE,
)


_MONTHS = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")


def _date_from_links(tr) -> date | None:
    """Date in the file name of the decree (``LFPC_ref26_04jun14.pdf``), for the rows
    where the page has a typo ("DOF 04-06-214") or leaves out "DOF"."""
    for a in tr.find_all("a"):
        m = re.search(r"_ref_?\d+_(\d{2})([a-z]{3})(\d{2})\b", (a.get("href") or "").lower().replace("_ima", ""))
        if m and m.group(2) in _MONTHS:
            year = int(m.group(3))
            century = 1900 if year > date.today().year % 100 else 2000
            try:
                return date(century + year, _MONTHS.index(m.group(2)) + 1, int(m.group(1)))
            except ValueError:
                return None
    return None


def parse_reform_page(html: str, ref_url: str) -> ReformHistory:
    soup = BeautifulSoup(_STRAY_INLINE_RE.sub(r"\1", html), "html.parser")
    history = ReformHistory(ref_url=ref_url)
    decrees: dict[int, Decree] = {}
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 2:
            continue
        number_text = _clean(tds[0].get_text())
        if not number_text.isdigit():
            continue
        body = tds[1]
        rest = " ".join(_clean(td.get_text(" ")) for td in tds[1:])
        m = re.search(r"DOF\s*(\d{1,2}-\d{1,2}-\d{4})", rest)
        if not m:
            # Constitution layout: a separate cell holding just dd/mm/yyyy.
            for td in tds[2:]:
                m = re.fullmatch(r"(\d{1,2}/\d{1,2}/\d{4})", _clean(td.get_text()))
                if m:
                    break
        day = parse_date(m.group(1)) if m else _date_from_links(tr)
        if day is None:
            continue
        pdf_url = image_url = doc_url = None
        for a in tr.find_all("a"):
            href = a.get("href") or ""
            low = href.lower()
            if low.endswith(".doc") and doc_url is None:
                doc_url = urljoin(ref_url, href)
            elif low.endswith("_ima.pdf") and image_url is None:
                image_url = urljoin(ref_url, href)
            elif low.endswith(".pdf") and pdf_url is None:
                pdf_url = urljoin(ref_url, href)
        first_p = body.find("p")
        title = _clean(first_p.get_text(" ") if first_p else body.get_text(" "))
        title = re.sub(r"\s*\|.*$", "", title)
        title = re.sub(r"\s+([.,;:])", r"\1", title)  # "Trabajo ." -> "Trabajo."
        number = int(number_text)
        decrees.setdefault(
            number,
            Decree(
                number=number,
                title=title,
                dof_date=day,
                pdf_url=pdf_url or image_url,
                doc_url=doc_url,
            ),
        )
    history.decrees = sorted(decrees.values(), key=lambda d: d.number)

    text = soup.get_text(" ")
    m = re.search(r"Publicaci[óo]n Original:\s*\|?\s*DOF\s*(\d{2}-\d{2}-\d{4})", _clean(text))
    if m:
        history.original_date = parse_date(m.group(1))
    for a in soup.find_all("a"):
        href = a.get("href") or ""
        if "_orig_" in href.lower() and history.original_url is None and "_fe_" not in href.lower():
            history.original_url = urljoin(ref_url, href)
    seen: set[date] = set()
    head = _clean(text).split("Decretos de Reforma", 1)[0]
    for m in re.finditer(r"Fe de\s+erratas\s*\|\s*DOF\s*(\d{2}-\d{2}-\d{4})", head):
        day = parse_date(m.group(1))
        if day and day not in seen:
            seen.add(day)
            history.errata.append((day, None))
    return history


# regley/Reg_LISR_060516.doc -> Reg_LISR. A decree has "_orig_", "_ref03_", "_cant01_" or "_fe_".
_REGULATION_FILE_RE = re.compile(r"regley/(?P<key>[^/]+?)(?:_\d{6})?(?:\.doc)?\.doc$", re.IGNORECASE)
_REGULATION_DECREE_RE = re.compile(
    r"_(?P<kind>orig|ref|cant|fe)_?\d*_(?P<d>\d{2})(?P<m>[a-z]{3})(?P<y>\d{2})", re.IGNORECASE
)
AMOUNTS = "cantidades"
_AMOUNTS_TITLE = "Actualización de cantidades"
_REFORM_TITLE = "Decreto de reforma"


def parse_regulations(html: str, base_url: str = REGULATIONS_URL) -> list[IndexEntry]:
    """Regulations of federal laws in force, with their reforms.

    A row reads "REGLAMENTO de la Ley Aduanera, Original DOF 20/04/2015, Cantidades DOF
    22/12/2017, 24/12/2020, Reforma DOF 23/02/2026", and each date links to its decree.
    """
    soup = BeautifulSoup(html, "html.parser")
    entries: list[IndexEntry] = []
    for tr in soup.find_all("tr"):
        if tr.find("tr"):
            continue
        text = _clean(tr.get_text(" "))
        # Abrogated regulations stay on the page with an "A" for a number. The row of the
        # one of the LISR has "nos": a typo, it is in force.
        if not (m := re.match(r"(\d+|[a-z]+)\s+(?=REGLAMENTO)", text)) or "Reglamento Abrogado" in text:
            continue
        key = doc_url = pdf_url = None
        links: dict[date, str] = {}
        original_url = None
        for a in tr.find_all("a"):
            href = (a.get("href") or "").strip()
            if d := _REGULATION_DECREE_RE.search(href):
                if d["m"].lower() not in _MONTHS:
                    continue
                year = int(d["y"]) + (1900 if int(d["y"]) > date.today().year % 100 else 2000)
                url = urljoin(base_url, href)
                try:
                    links[date(year, _MONTHS.index(d["m"].lower()) + 1, int(d["d"]))] = url
                except ValueError:
                    continue
                if d["kind"].lower() == "orig":
                    original_url = url
            elif f := _REGULATION_FILE_RE.search(href):
                key, doc_url = f["key"], urljoin(base_url, href)
            elif href.lower().startswith("regley/") and href.lower().endswith(".pdf"):
                pdf_url = urljoin(base_url, href)
        if not key:
            continue
        body = re.sub(r"(\d)\s+/", r"\1/", text[m.end() :])  # "DOF 04 /05/2000"
        head = re.split(r"\b(?:Nuevo\s+)?Original DOF\b|\s\d{1,2}/\d{1,2}/\d{4}", body, maxsplit=1)[0]
        name = _clean(re.sub(r"\(\s*Antes\b.*$", "", head))
        published, reforms, amounts = None, [], []
        for label, dates in re.findall(
            r"(Original|Reforma\s?s?|Cantidades|Fe de E\.?) DOF ((?:\d{1,2}/\d{1,2}/\d{4}[\s,]*)+)", body
        ):
            days = [d for x in re.findall(r"\d{1,2}/\d{1,2}/\d{4}", dates) if (d := parse_date(x))]
            if label == "Original":
                published = days[0]
            elif label.startswith("Reforma"):
                reforms += days
            elif label == "Cantidades":
                amounts += days
        published = published or parse_date(body)
        # The next cell repeats the date of publication, right after the last reform.
        reforms = [d for d in reforms if d != published]
        amounts = [d for d in amounts if d != published]
        # Two decrees can be of the same day (RLGVS, 17-04-2014).
        days = sorted([(d, _REFORM_TITLE) for d in reforms] + [(d, _AMOUNTS_TITLE) for d in amounts])
        history = ReformHistory(
            ref_url=base_url,
            original_date=published,
            original_url=original_url,
            decrees=[
                Decree(
                    number=i,
                    title=t,
                    dof_date=d,
                    doc_url=links.get(d),
                    kind=AMOUNTS if t == _AMOUNTS_TITLE else None,
                )
                for i, (d, t) in enumerate(days, 1)
            ],
        )
        last = max((d for d, _ in days), default=None)
        entries.append(
            IndexEntry(
                number=int(m[1]) if m[1].isdigit() else len(entries) + 1,
                name=name,
                ref_url=base_url,
                published=published,
                last_reform=last,
                doc_url=doc_url,
                pdf_url=pdf_url,
                key=key,
                reforms=history,
            )
        )
    return entries


def titles_from_text(history: ReformHistory, markdown: str) -> None:
    """The page gives only the dates of the reforms; the text of the regulation, at its end,
    has the title of each decree followed by "Publicado en el Diario Oficial ... el ..."."""
    found: dict[date, list[str]] = {}
    for m in re.finditer(
        r"^#{2,4} (?P<title>.+)\n\n\*?Publicad[oa] en el Diario Oficial de la Federaci[oó]n el "
        r"(?P<d>\d{1,2})[oº°]?\.? de (?P<m>[a-z]+) de (?P<y>\d{4})",
        markdown,
        re.MULTILINE | re.IGNORECASE,
    ):
        month = m["m"].lower()[:3]
        if month in _MONTHS:
            day = date(int(m["y"]), _MONTHS.index(month) + 1, int(m["d"]))
            found.setdefault(day, []).append(m["title"].replace("\\", ""))
    for decree in history.decrees:
        if titles := found.get(decree.dof_date):
            decree.title = titles.pop(0) if len(titles) > 1 else titles[0]
