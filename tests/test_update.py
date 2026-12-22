"""End to end: a law changes at the source and the update commits it as the bot."""

import subprocess
from datetime import date
from pathlib import Path

import pytest

from leyes_mx.build import Workspace, update
from leyes_mx.catalog import compare_with_index
from leyes_mx.gitutil import BOT_EMAIL, BOT_NAME, commit_as_bot
from leyes_mx.render import read_front_matter
from leyes_mx.sources import INDEX_URL, REGULATIONS_URL, parse_index

FIXTURE = Path(__file__).parent / "fixtures" / "mini-ley.doc"
BASE = "https://www.diputados.gob.mx/LeyesBiblio/"

INDEX = """<table><tr><td>1</td>
<td><a href="ref/lp.htm">LEY de Prueba</a> DOF 02/01/2020</td>
<td>DOF {last}</td>
<td><a href="doc/LP.doc">doc</a></td></tr></table>"""

REFORMS = """<p>Publicación Original: | DOF 02-01-2020 |</p><table>
<tr><td>1</td><td><p>DECRETO por el que se reforma la Ley de Prueba.</p>
<p>| <a href="lp/LP_ref01_15mar24.pdf">DOF 15-03-2024</a> |</p></td></tr></table>"""


class FakeClient:
    def __init__(self, last: str):
        self.last = last
        self.requests: list[str] = []

    def get(self, url: str) -> bytes:
        self.requests.append(url)
        if url == INDEX_URL:
            return INDEX.format(last=self.last).encode()
        if url == REGULATIONS_URL:
            return b"<table></table>"
        if url == BASE + "doc/LP.doc":
            return FIXTURE.read_bytes()
        if url == BASE + "ref/lp.htm":
            return REFORMS.encode()
        raise AssertionError(f"unexpected request {url}")


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout


def test_update_writes_and_commits_as_the_bot(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n  - {key: lp, slug: lp, group: general}\n"
    )
    ws = Workspace(tmp_path)

    results = update(FakeClient("15/03/2024"), ws, commit=True)
    assert [(r.slug, r.status) for r in results] == [("lp", "new")]

    text = (tmp_path / "leyes" / "lp.md").read_text()
    fm = read_front_matter(text)
    assert fm["title"] == "Ley de Prueba" and fm["articles"] == 3
    assert str(fm["last_reform_dof"]) == "2024-03-15"
    assert "#### Artículo 2o. Bis." in text

    log = git(tmp_path, "log", "--format=%an|%ae|%cn|%ce|%aI|%s").splitlines()
    law_commit = next(line for line in log if "DOF" in line)
    an, ae, cn, ce, ad, subject = law_commit.split("|")
    assert (an, ae, cn, ce) == (BOT_NAME, BOT_EMAIL, BOT_NAME, BOT_EMAIL)
    assert ad == "2024-03-15T12:00:00-06:00"
    # A law that enters the repository starts with its current text.
    assert subject == "LP: texto vigente al DOF 15-03-2024"

    # Nothing changed at the source: no download, no commit.
    client = FakeClient("15/03/2024")
    again = update(client, ws, commit=True)
    assert [r.status for r in again] == ["unchanged"]
    assert client.requests == [INDEX_URL, REGULATIONS_URL]
    assert len(git(tmp_path, "log", "--format=%H").split()) == len(log)


def test_reform_of_a_tracked_law_cites_the_decree(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n  - {key: lp, slug: lp, group: general}\n"
    )
    ws = Workspace(tmp_path)
    update(FakeClient("15/03/2024"), ws, commit=True)
    # Pretend the tracked text predates the reform, then let the update find it.
    path = tmp_path / "leyes" / "lp.md"
    text = path.read_text().replace("last_reform_dof: 2024-03-15", "last_reform_dof: 2023-01-01")
    text = text.replace("source_sha256: ", "source_sha256: 0", 1)
    path.write_text(text)
    git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "older text")
    (tmp_path / "data" / "indice.json").unlink()
    update(FakeClient("15/03/2024"), ws, commit=True)
    subject, _, body = git(tmp_path, "log", "-1", "--format=%s%n%n%b", "--", "leyes/lp.md").partition("\n\n")
    assert subject == "LP: reforma DOF 15-03-2024"
    assert "DECRETO por el que se reforma la Ley de Prueba. (DOF 15-03-2024)" in body


def test_a_law_that_leaves_the_index_does_not_stop_the_rest(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n"
        "  - {key: lp, slug: lp, group: general}\n"
        "  - {key: pef_2027, slug: pef-2027, group: general}\n"
    )
    results = update(FakeClient("15/03/2024"), Workspace(tmp_path))
    assert [(r.slug, r.status) for r in results] == [("pef-2027", "gone"), ("lp", "new")]


def test_an_index_without_our_laws_is_an_error(tmp_path: Path):
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n  - {key: otra, slug: otra, group: general}\n"
    )
    with pytest.raises(LookupError):
        update(FakeClient("15/03/2024"), Workspace(tmp_path))


def test_new_laws_of_the_index_are_reported():
    index = parse_index(INDEX.format(last="15/03/2024"))
    assert compare_with_index([], index) == ([], ["lp"])


def test_laws_published_before_1970_can_be_committed(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "lounam.md").write_text("texto")
    commit_as_bot(tmp_path, ["lounam.md"], "LOUNAM: publicación original DOF 06-01-1945", date(1945, 1, 6))
    assert (
        git(tmp_path, "log", "-1", "--format=%as %s").strip()
        == "1970-01-01 LOUNAM: publicación original DOF 06-01-1945"
    )


def test_a_law_is_retried_until_its_file_catches_up_with_the_index(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n  - {key: lp, slug: lp, group: general}\n"
    )
    ws = Workspace(tmp_path)
    update(FakeClient("15/03/2024"), ws, commit=True)

    # The index announces a reform and the .doc is still the old one (LFDA, 19-12-2026).
    late = FakeClient("18/12/2026")
    assert [r.status for r in update(late, ws, commit=True)] == ["waiting"]
    assert BASE + "ref/lp.htm" in late.requests  # the list of reforms is refreshed anyway
    # The next day too, although the index does not move.
    assert [r.status for r in update(FakeClient("18/12/2026"), ws, commit=True)] == ["waiting"]
    assert git(tmp_path, "status", "--short", "leyes", "data").strip() == ""

    # A file that never gets that date is not fetched forever.
    waiting = tmp_path / "data" / "en-espera.json"
    waiting.write_text('{"lp": "2026-01-01"}')
    client = FakeClient("18/12/2026")
    assert [r.status for r in update(client, ws)] == ["unchanged"]
    assert client.requests == [INDEX_URL, REGULATIONS_URL]
    assert waiting.read_text().strip() == "{}"


def test_history_since_is_the_first_version_in_git(tmp_path: Path):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "catalog.yml").write_text(
        "groups: {general: General}\nlaws:\n  - {key: lp, slug: lp, group: general}\n"
    )
    path = tmp_path / "leyes" / "lp.md"
    path.parent.mkdir()
    for day in (date(2003, 7, 23), date(2023, 1, 1)):
        # Without ``history_since``, like the first laws of the repository.
        path.write_text(f"---\nslug: lp\npublished_dof: 2020-01-02\nlast_reform_dof: {day}\n---\n\ntexto\n")
        commit_as_bot(tmp_path, ["leyes/lp.md"], f"LP: texto DOF {day}", day)
    update(FakeClient("15/03/2024"), Workspace(tmp_path), commit=True)
    assert str(read_front_matter(path.read_text())["history_since"]) == "2003-07-23"
