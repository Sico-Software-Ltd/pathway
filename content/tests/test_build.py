"""The build: it catches mistakes, always makes the same files, and lets nothing private through."""

import copy
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT / "content"))

import build  # noqa: E402

COURSE = json.loads((ROOT / "content" / "course.json").read_text())
# Shapes of things that must never be published. Names of private things aren't listed: this file is public too.
SECRETS = [
    r"sk-ant-[A-Za-z0-9_-]{8}", r"-----BEGIN [A-Z ]*PRIVATE KEY", r"gh[pousr]_[A-Za-z0-9]{20}", r"github_pat_",
    r"AKIA[0-9A-Z]{16}", r"AIza[0-9A-Za-z_-]{30}", r"GOCSPX-", r"xox[abprs]-", r"re_[A-Za-z0-9]{20}", r"AGE-SECRET-KEY",
]
EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)*\.[a-z]{2,})", re.I)
PRETEND = {"example.com", "example.org", "anthropic.com"}


def tracked() -> list[Path]:
    """What would be published: tracked files, and new ones git isn't ignoring."""
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / n for n in names.stdout.splitlines() if (ROOT / n).is_file()]


def test_the_course_has_no_problems():
    assert build.problems(COURSE) == []


@pytest.mark.parametrize(("change", "says"), [
    (lambda c: c["missions"][0]["learn"][0].update(u="https://evil.example/x"), "isn't on the list"),
    (lambda c: c["missions"][0]["learn"][0].update(u="javascript:alert(1)"), "isn't on the list"),
    (lambda c: c["missions"][0]["learn"][0].update(u="http://code.claude.com/"), "isn't on the list"),
    (lambda c: c["missions"][0]["learn"][0].update(u="https://code.claude.com@evil.example/"), "isn't on the list"),
    (lambda c: c["missions"][3]["steps"].append("One more"), "reads"),
    (lambda c: c["lessons"][0].update(ids=["nope"]), "unknown item"),
    (lambda c: c["missions"][0].update(pre=[c["missions"][5]["id"]]), "groundwork"),
])
def test_mistakes_are_caught(change, says):
    course = copy.deepcopy(COURSE)
    change(course)
    assert [p for p in build.problems(course) if says in p]


def test_the_starter_is_unsolved_and_the_same_every_time():
    _, files = build.build()
    assert {"README.md", "CLAUDE.md", "LICENSE", "uv.lock", "data/missions.json"} <= files.keys()
    assert files["src/course_coach/llm.py"].count(b"raise NotImplementedError") == 3
    body = build.zipped(files)
    assert body == build.zipped(build.build()[1])
    names = zipfile.ZipFile(io.BytesIO(body)).namelist()
    assert all(n.startswith("course-coach/") and ".." not in n for n in names)


@pytest.mark.parametrize("name", [".env", ".env.local", "course_coach.db", "notes/x.md", "data/x.json", ".claude/settings.local.json", "src/course_coach/../x.py"])
def test_a_stray_file_never_gets_into_the_starter(name):
    assert not build.STARTER.fullmatch(name)


def test_no_secrets_or_real_email_addresses():
    for path in tracked():
        text = path.read_bytes().decode("utf-8", "ignore")
        where = path.relative_to(ROOT)
        if path == Path(__file__):
            continue
        assert not [p for p in SECRETS if re.search(p, text)], where
        if where.name not in {"pnpm-lock.yaml", "uv.lock"} and path.suffix != ".woff2":
            assert not [m.group() for m in EMAIL.finditer(text) if ".".join(m.group(1).lower().split(".")[-2:]) not in PRETEND], where
