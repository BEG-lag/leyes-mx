"""Assemble the final Markdown files: front matter + body, and reform timelines."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

import yaml

from .parse import ParsedLaw, escape_md
from .sources import AMOUNTS, ReformHistory
from .vigencia import InForce, Status, in_force, law_status


class _PlainDumper(yaml.SafeDumper):
    """Write a date that appears twice twice, not as a YAML alias (``&id001``)."""

    def ignore_aliases(self, data: object) -> bool:
        return True


@dataclass
class SourceInfo:
    url: str
    sha256: str
    retrieved: date
    archived_url: str | None = None


def _dmy(day: date | None) -> str:
    return day.strftime("%d-%m-%Y") if day else ""


def front_matter(
    *,
    title: str,
    abbreviation: str,
    slug: str,
    published: date | None,
    last_reform: date | None,
    articles: int,
    source: SourceInfo,
    reforms_url: str | None,
    history_since: date | None = None,
    kind: str | None = None,
    last_decree: date | None = None,
    status: Status | None = None,
    force: InForce | None = None,
    force_note: str | None = None,
    publisher: str | None = None,
) -> str:
    """``last_reform_dof`` is the date of the text: the latest thing it has, which may be new
    amounts, a ruling or an erratum. ``last_decree_dof`` is there only when the last *reform* is
    another date (empty: it was never reformed)."""
    data: dict[str, object] = {"title": title, "abbreviation": abbreviation, "slug": slug}
    if kind:
        data["kind"] = kind
    data |= {
        "published_dof": published,
        "last_reform_dof": last_reform,
    }
    if last_decree != last_reform:
        data["last_decree_dof"] = last_decree
    if status:  # what the Cámara says of the whole law
        data["status"] = status.kind
        if status.since:
            data["status_since"] = status.since
        data["status_note"] = status.note
    if force and force.since:  # in force later than its publication
        data["in_force"] = force.since
    if force and force.until:
        data["in_force_until"] = force.until
    if force and force.deferred:
        data["deferred"] = [{"dof": d, "in_force": e} for d, e in force.deferred.items()]
    if force_note:
        data["in_force_note"] = force_note
    data["articles"] = articles
    if publisher:  # when it is not the Cámara de Diputados
        data["publisher"] = publisher
    data["source"] = source.url
    if source.archived_url:
        data["archived"] = source.archived_url
    data["source_sha256"] = source.sha256
    data["retrieved"] = source.retrieved
    if reforms_url:
        data["reforms"] = reforms_url
    if history_since:  # DOF date of the oldest version of the law in this repository
        data["history_since"] = history_since
    dumped = yaml.dump(data, Dumper=_PlainDumper, sort_keys=False, allow_unicode=True, width=1000)
    return f"---\n{dumped}---\n"


def render_law(
    parsed: ParsedLaw,
    *,
    title: str,
    abbreviation: str,
    slug: str,
    published: date | None,
    source: SourceInfo,
    reforms_url: str | None,
    history_since: date | None = None,
    kind: str | None = None,
    previous: date | None = None,
    decrees: Iterable[date] = (),
    enacted_in_force: tuple[date | None, str | None] = (None, None),
) -> str:
    """``previous`` is the DOF date of the version before this one, and ``decrees`` the dates of
    the reforms of the law: with them the text says when its last reforms are in force. ``enacted_in_force``
    is what catalog.yml says of the law before any reform."""
    # The list of decrees decides; the header of some laws gives the last one in another way.
    decrees = list(decrees)
    day = parsed.last_reform
    reformed = [d for d in decrees if day and d <= day] + ([parsed.last_decree] if parsed.last_decree else [])
    force, note = in_force(parsed.markdown_body, title, previous, parsed.last_reform, decrees), None
    if parsed.last_reform is None and enacted_in_force[0]:
        since, note = enacted_in_force
        force = InForce(since=since, until=force.until if force else None)
    fm = front_matter(
        title=title,
        abbreviation=abbreviation,
        slug=slug,
        published=published,
        last_reform=parsed.last_reform,
        articles=parsed.article_count,
        source=source,
        reforms_url=reforms_url,
        history_since=history_since,
        kind=kind,
        last_decree=max(reformed, default=None),
        status=law_status(parsed.markdown_body),
        force=force,
        force_note=note,
    )
    return fm + "\n" + parsed.markdown_body


def read_front_matter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    return yaml.safe_load(text[4:end]) or {}


def render_reforms(title: str, slug: str, history: ReformHistory, published: date | None) -> str:
    """Human-readable reform timeline, newest first."""
    decrees = sorted(history.decrees, key=lambda d: (d.dof_date, d.number), reverse=True)
    amounts = sum(d.kind == AMOUNTS for d in decrees)
    lines = [
        f"# {title}: reformas",
        "",
        f"Texto vigente: [`{slug}.md`]({slug}.md) · Fuente: [LeyesBiblio, Cámara de Diputados]({history.ref_url})",
        "",
        f"Publicación original en el DOF: **{_dmy(published or history.original_date)}** · "
        f"Decretos de reforma: **{len(decrees) - amounts}**"
        + (f" · Actualizaciones de cantidades: **{amounts}**" if amounts else ""),
        "",
    ]
    if decrees:
        lines += ["| # | DOF | Decreto |", "|---:|---|---|"]
        for d in decrees:
            when = f"[{_dmy(d.dof_date)}]({d.pdf_url})" if d.pdf_url else _dmy(d.dof_date)
            title_md = escape_md(d.title).replace("|", "\\|")
            lines.append(f"| {d.number} | {when} | {title_md} |")
    else:
        lines.append("Sin reformas desde su publicación.")
    lines.append("")
    return "\n".join(lines)
