import subprocess
from datetime import date

from leyes_mx.gitutil import commit_as_bot, version_days
from leyes_mx.site import (
    _replace_block,
    _versions_in_git,
    changes_md,
    history_block,
    laws_table,
    stats_line,
)

DATA = {
    "generated": "2026-10-07",
    "groups": {"constitucion": "Constitución", "energia": "Energía"},
    "laws": [
        {
            "slug": "cpeum",
            "group": "constitucion",
            "title": "Constitución Política de los Estados Unidos Mexicanos",
            "abbreviation": "CPEUM",
            "published": "1917-02-05",
            "last_reform": "2026-10-07",
            "last_decree": "2026-10-07",
            "status": None,
            "articles": 136,
            "decrees": 285,
            "versions": 44,
            "history_since": "2006-04-07",
            "reforms_url": "https://x/leyes/cpeum.reformas.md",
        },
        {
            "slug": "lse",
            "group": "energia",
            "title": "Ley del Sector Eléctrico",
            "abbreviation": "LSE",
            "published": "2025-03-18",
            "last_reform": "",
            "last_decree": "",
            "status": None,
            "articles": 188,
            "decrees": 0,
            "versions": 1,
            "history_since": "2025-03-18",
            "reforms_url": None,  # read from the DOF: it has no list of reforms yet
        },
    ],
    "recent": [
        {
            "date": "2026-10-07",
            "slug": "cpeum",
            "abbreviation": "CPEUM",
            "title": "DECRETO por el que se reforman los artículos 82 | 116.",
            "pdf": "https://x/285.pdf",
        }
    ],
    "totals": {
        "laws": 2,
        "articles": 324,
        "decrees": 285,
        "versions": 45,
        "laws_with_history": 1,
        "regulations": 0,
        "regulation_articles": 0,
        "earliest_version": "2006-04-07",
    },
}


def test_laws_table_in_both_languages():
    en = laws_table(DATA, "en")
    assert (
        "| [Constitución Política de los Estados Unidos Mexicanos](leyes/cpeum.md) | CPEUM | 05-02-1917 | 07-10-2026 | 136 |"
        in en
    )
    assert "| 18-03-2025 | none | 188 |" in en
    assert "sin reforma" in laws_table(DATA, "es")


def test_new_amounts_are_not_a_reform():
    # LGSM: its last reform is of 2023; every December the amounts are updated.
    law = DATA["laws"][0] | {"last_decree": "2023-10-20", "last_reform": "2025-12-26"}
    data = DATA | {"laws": [law, DATA["laws"][1] | {"status": "invalidada"}]}
    es = laws_table(data, "es")
    assert "| 20-10-2023 (act. 26-12-2025) |" in es and "(**invalidada por la SCJN**)" in es


def test_stats_and_history_blocks_use_the_totals():
    assert stats_line(DATA).startswith("**2 laws** · **324 articles** · **285 reform decrees**")
    assert "1 laws with history · **0 regulations**" in stats_line(DATA)
    block = history_block(DATA)
    assert "**45 versions**" in block and "| 44 | 2006-04-07 |" in block
    assert "lse" not in block.split("| Law |")[1]


def test_changes_escapes_pipes_and_links_decrees():
    md = changes_md(DATA)
    assert "[07-10-2026](https://x/285.pdf)" in md and "82 \\| 116." in md


def test_replace_block_keeps_markers():
    text = "a\n<!-- x:start -->\nold\n<!-- x:end -->\nb"
    assert _replace_block(text, "x", "new\n") == "a\n<!-- x:start -->\nnew\n<!-- x:end -->\nb"


def test_versions_count_reforms_and_not_parser_fixes(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.name", "Persona")
    git("config", "user.email", "persona@example.com")
    law = tmp_path / "ley.md"
    law.write_text("uno")
    commit_as_bot(tmp_path, ["ley.md"], "LEY: texto", date(2020, 1, 2))
    law.write_text("dos")
    git("commit", "-qam", "parse: corrección del lector")
    assert _versions_in_git(tmp_path, "ley.md") == 1
    assert version_days(tmp_path, "ley.md") == [date(2020, 1, 2)]
    commit_as_bot(tmp_path, ["ley.md"], "LEY: texto", date(2020, 1, 2))
    law.write_text("tres")
    commit_as_bot(tmp_path, ["ley.md"], "LEY: publicación original DOF 06-01-1945", date(1945, 1, 6))
    assert version_days(tmp_path, "ley.md") == [date(1945, 1, 6), date(2020, 1, 2)]
