"""Build what the site needs from this folder and ../starter. Standard library only, no network.

    python3 content/build.py

Writes, into site/src/lib/generated/ (never committed):
  content.json   missions, exercises, cards, explanations and the Python files the page runs
  starter.zip    the starter project, with missions.json inside. Same input, same bytes.

Stops with a list of problems rather than write something wrong.
"""

import io
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "site" / "src" / "lib" / "generated"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "practice"))

from cards import CARDS  # noqa: E402
from concepts import C  # noqa: E402
from deeper import DEEPER  # noqa: E402
from exercises import X  # noqa: E402
from reader import read  # noqa: E402

# Every link in the course goes to one of these, over https. Add a host here on purpose, not by accident.
HOSTS = {
    "academy.claude.com", "anthropic.skilljar.com", "claude.com", "code.claude.com", "modelcontextprotocol.io",
    "platform.claude.com", "support.claude.com", "www.anthropic.com",
}
# What may go in the starter zip. A stray .env or database in the folder is an error, not a passenger.
STARTER = re.compile(
    r"\.claude/(settings\.json|rules/[a-z-]+\.md|skills/[a-z-]+/SKILL\.md)|\.env\.example|\.gitignore|\.python-version"
    r"|CLAUDE\.md|LICENSE|README\.md|pyproject\.toml|uv\.lock|docs/python-notes\.md|(src/course_coach|tests)/\w+\.py")
JUNK = {".venv", ".pytest_cache", ".ruff_cache", "__pycache__"}

BY_HAND = {
    "else:": ["else"], "and / not": ["and-or"], "async def": ["async-def"], "fn(**inputs)": ["double-star", "call"],
    "gather(..., return_exceptions=True)": ["gather", "kwargs"], "try: ... except Exception:": ["try", "except"],
}


def links(o):
    if isinstance(o, dict):
        if "u" in o:
            yield o["u"]
        for v in o.values():
            yield from links(v)
    elif isinstance(o, list):
        for v in o:
            yield from links(v)


def ideas_in(snippet: str) -> list[str]:
    """Which ideas a snippet uses, so the page can open the right explanations beside it."""
    if snippet in BY_HAND:
        return BY_HAND[snippet]

    def ideas(code: str, skip: set[str]) -> list[str]:
        got = read(code.replace("{...}", "{}"))  # "some dictionary", not a set holding an ellipsis
        if got["error"]:
            return []
        return [i for i in dict.fromkeys(i for row in got["rows"] for i in row["ids"]) if i not in skip]

    # As a value first ("isinstance(x, int)" means more than "a call"), then as a line of its own. A lone
    # "for x in y:" isn't finished Python, so give it something to do before reading it.
    tries = ((f"it = {snippet}", {"assign"}), (snippet, set()), (snippet + "\n    pass", {"ellipsis"}),
             ("try:\n    pass\n" + snippet + "\n    pass", {"ellipsis"}))
    for whole, skip in tries:
        found = ideas(whole, skip)
        if found:
            return found if len(found) == 1 else [i for i in found if i != "call"]
    return []


def problems(course: dict) -> list[str]:
    bad: list[str] = []
    missions = {m["id"]: m for m in course["missions"]}
    known = set(missions) | {p["id"] for p in course["proofs"]}
    order = [i for a in course["arcs"] for i in a["ids"]]
    place = {i: n for n, i in enumerate(order)}
    if order != [m["id"] for m in course["missions"]]:
        bad.append("The arcs and the missions list different missions, or in a different order")
    for m in course["missions"]:
        if len(m["reads"]) != len(m["steps"]):
            bad.append(f"{m['id']}: {len(m['steps'])} steps but {len(m['reads'])} reads")
        bad += [f"{m['id']} comes before its groundwork {p}" for p in m["pre"] if place.get(p, 999) > place[m["id"]]]
        bad += [f"{m['id']}: no reading"] if not m["learn"] else []
    for u in set(links(course)):
        parts = urlsplit(u)
        if parts.scheme != "https" or parts.netloc not in HOSTS:
            bad.append(f"Link to a place that isn't on the list: {u}")
    bad += [f"Lesson {r['t']}: unknown item {i}" for r in course["lessons"] for i in r["ids"] if i not in known]
    for later in course["later"]:
        bad += [f"later {later['id']}: unknown mission" for k in ("created_in", "fixed_by") if later[k] and later[k] not in missions]
    exercises = {x["id"] for x in X}
    if len(exercises) != len(X):
        bad.append("Two exercises share an id")
    for x in X:
        if x["m"] not in missions or not 0 <= x["s"] < len(missions[x["m"]]["steps"]):
            bad.append(f"Exercise {x['id']}: no such mission step")
        bad += [f"Exercise {x['id']}: no explanation behind {s!r}" for s, _ in x["need"] if not ideas_in(s)]
        if x["id"] not in DEEPER:
            bad.append(f"Exercise {x['id']}: nothing in deeper.py")
    for cid, xid, _, code, answers, _ in CARDS:
        if xid not in exercises or re.findall(r"_{3,}", code) != ["___"] or not answers:
            bad.append(f"Card {cid}: needs a real exercise, one ___ and an answer")
    return bad


def starter_files() -> dict[str, bytes]:
    base = ROOT / "starter"
    files = {}
    for path in sorted(base.rglob("*")):
        name = path.relative_to(base).as_posix()
        if path.is_symlink():
            raise SystemExit(f"starter/{name} is a link; the zip takes plain files only")
        if path.is_dir() or JUNK & set(path.relative_to(base).parts):
            continue
        if not STARTER.fullmatch(name):
            raise SystemExit(f"starter/{name} isn't on the list of files that belong in the starter")
        files[name] = path.read_bytes()
    return files


def zipped(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, body in sorted(files.items()):
            info = zipfile.ZipInfo(f"course-coach/{name}", (2026, 1, 1, 0, 0, 0))
            info.external_attr, info.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(info, body)
    return buf.getvalue()


def build() -> tuple[dict, dict[str, bytes]]:
    """The page's content, and the starter's files."""
    course = json.loads((HERE / "course.json").read_text())
    bad = problems(course)
    if bad:
        raise SystemExit("Not built:\n  " + "\n  ".join(bad))
    place = {m["id"]: n for n, m in enumerate(course["missions"])}
    exercises = sorted(X, key=lambda x: place[x["m"]])  # stable: keeps the written order inside a mission
    practice = {
        "ex": [{**x, **DEEPER[x["id"]], "ideas": [ideas_in(s) for s, _ in x["need"]]} for x in exercises],
        "cards": [dict(zip(("id", "x", "q", "code", "a", "why"), c, strict=True)) for c in CARDS],
        "concepts": list(C.values()),
        "py": {n: (HERE / "practice" / n).read_text() for n in ("fake_anthropic.py", "harness.py", "reader.py")},
    }
    missions = [{**m, "practice": [{"step": x["s"] + 1, "id": x["id"], "t": x["t"], "need": x["need"]}
                                   for x in exercises if x["m"] == m["id"]]} for m in course["missions"]]
    inside = {"arcs": course["arcs"], "later": course["later"], "missions": missions, "proofs": course["proofs"]}
    files = starter_files()
    files["data/missions.json"] = (json.dumps(inside, indent=1, ensure_ascii=False) + "\n").encode()
    return {**course, "practice": practice}, files


def main() -> None:
    content, files = build()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "content.json").write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")) + "\n")
    (OUT / "starter.zip").write_bytes(zipped(files))
    print(f"Built: {len(content['missions'])} missions, {len(content['practice']['ex'])} exercises, "
          f"{len(content['practice']['cards'])} cards, {len(content['lessons'])} lessons, {len(files)} starter files")


if __name__ == "__main__":
    main()
