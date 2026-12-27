"""The exercises: every answer passes, every starting point doesn't, and every line can be explained."""

import sys
from pathlib import Path

import anthropic.types as real
import pytest

PRACTICE = Path(__file__).parent.parent / "practice"
sys.path.insert(0, str(PRACTICE))

import fake_anthropic  # noqa: E402
import harness  # noqa: E402
from concepts import C  # noqa: E402
from deeper import DEEPER  # noqa: E402
from exercises import X  # noqa: E402
from reader import read  # noqa: E402

by_id = pytest.mark.parametrize("x", X, ids=lambda x: x["id"])


def run(code, x):
    # A copy of sys.modules, so the stand-in never replaces the real SDK for other tests.
    before = sys.modules.get("anthropic")
    try:
        return harness.run(code, x["chk"])
    finally:
        sys.modules["anthropic"] = before


@by_id
def test_solution_passes(x):
    result = run(x["sol"], x)
    assert result["error"] is None
    assert result["checks"]
    assert [c for c in result["checks"] if not c["ok"]] == []


@by_id
def test_starting_code_fails(x):
    result = run(x["start"], x)
    assert result["error"] or not all(c["ok"] for c in result["checks"])


def test_stand_in_only_has_fields_the_real_sdk_has():
    """If the SDK renames something, the practice version must follow."""
    fake_reply = fake_anthropic.reply("hi")
    assert set(vars(fake_reply)) <= set(real.Message.model_fields)
    assert set(vars(fake_reply.usage)) <= set(real.Usage.model_fields)
    assert set(vars(fake_anthropic.text("hi"))) <= set(real.TextBlock.model_fields)
    tool = fake_anthropic.tool_use("search", {"q": "x"})
    assert set(vars(tool)) <= set(real.ToolUseBlock.model_fields)


# ---- explanations, examples and stepping through ----
def play(code, example="", **kw):
    before = sys.modules.get("anthropic")
    try:
        return harness.play(code, example, **kw)
    finally:
        sys.modules["anthropic"] = before


@by_id
def test_every_line_is_explained(x):
    d = DEEPER[x["id"]]
    for code in (x["sol"], x["start"], d["example"]):
        result = read(code)
        assert result["error"] is None
        assert not [r for r in result["rows"] if "beyond me" in r["text"] or not r["text"]]
        assert {i for r in result["rows"] for i in r["ids"]} <= set(C)


@by_id
def test_example_runs_and_prints(x):
    plain = play(x["sol"], DEEPER[x["id"]]["example"])
    assert plain["error"] is None
    assert plain["out"].strip()
    stepped = play(x["sol"], DEEPER[x["id"]]["example"], trace=True)
    assert stepped["out"] == plain["out"]
    assert stepped["steps"] and not stepped["full"]


@pytest.mark.parametrize("c", C.values(), ids=lambda c: c["id"])
def test_idea_has_an_example_that_shows_it(c):
    assert c["id"] in {i for r in read(c["demo"])["rows"] for i in r["ids"]}
    result = play(c["demo"])
    assert result["error"] is None
    assert result["out"].strip()


def test_reader_survives_unfinished_code():
    assert read("def f(:\n")["error"]["line"] == 1
    assert read("")["rows"] == []
    assert read("x = [1, 2\ny = 3")["error"]


def test_steps_show_what_changed():
    steps = play(
        "def total(ns):\n    t = 0\n    for n in ns:\n        t += n\n    return t\n",
        "total([1, 2])",
        trace=True,
    )["steps"]
    assert [s["vars"]["t"] for s in steps if "t" in s["changed"]] == ["0", "1", "3"]
    assert [s["value"] for s in steps if s["kind"] == "return"] == ["3"]


def test_a_loop_that_never_ends_stops_being_recorded():
    result = play("for i in range(5000):\n    x = i\n", trace=True)
    assert result["full"]
    assert len(result["steps"]) == harness.MAX_STEPS
