"""Runs one practice exercise: your code, then its checks. Returns plain data.

The same file runs in the page (Pyodide) and in pytest (CPython), so a check that passes in
the tests passes on the bench.
"""

import asyncio
import builtins
import contextlib
import difflib
import io
import json
import re
import sys
import traceback

MAX_OUT = 4000


class Mismatch(AssertionError):
    pass


def show(v):
    s = repr(v)
    return s if len(s) <= 300 else s[:297] + "..."


def eq(got, want, hint=""):
    if got != want:
        extra = ""
        if got is None and want is not None:
            extra = " A function with no `return` gives back None."
        elif type(got) is not type(want) and str(got) == str(want):
            extra = f" Same characters, different type: yours is {type(got).__name__}, it should be {type(want).__name__}."
        raise Mismatch(f"Got {show(got)}, expected {show(want)}.{extra}{' ' + hint if hint else ''}")


def near(got, want, hint=""):
    if got is None or isinstance(got, bool) or not isinstance(got, (int, float)):
        eq(got, want, hint)
        raise Mismatch(f"Got {show(got)}, expected a number.")
    if abs(got - want) > max(1e-9, abs(want) * 1e-6):
        raise Mismatch(f"Got {got:.10g}, expected {want:.10g}.{' ' + hint if hint else ''}")


def ok(cond, msg):
    if not cond:
        raise Mismatch(msg)


def raises(kind, fn, msg=""):
    try:
        fn()
    except kind as e:
        return e
    raise Mismatch(msg or f"That should have raised {kind.__name__}, but nothing went wrong.")


# ---- async, without a real event loop: sleeps are instant, but the clock still counts them ----
class _Clock:
    def __init__(self, loop):
        self.loop = loop

    def select(self, timeout):
        if timeout is None:
            raise RuntimeError("Everything is waiting and nothing will ever wake it up.")
        self.loop.now += max(0, timeout)
        return []


class PracticeLoop(asyncio.BaseEventLoop):
    def __init__(self):
        super().__init__()
        self.now = 0.0
        self._selector = _Clock(self)

    def time(self):
        return self.now

    def _process_events(self, events):
        pass

    def _write_to_self(self):
        pass


def run_async(coro):
    """Run a coroutine. Returns (result, seconds it would have taken)."""
    if not asyncio.iscoroutine(coro):
        raise Mismatch("That should be an `async def` function, so calling it gives something to await.")
    outer = asyncio._get_running_loop()
    asyncio._set_running_loop(None)
    loop = PracticeLoop()
    try:
        return loop.run_until_complete(coro), round(loop.now, 3)
    finally:
        loop.close()
        asyncio._set_running_loop(outer)


# ---- errors in plain English ----
def _names(ns):
    return [n for n in {**vars(builtins), **ns} if not n.startswith("_")]


def explain(e, code, ns):
    kind, msg = type(e).__name__, (e.msg or "") if isinstance(e, SyntaxError) else str(e)
    if "___" in msg and kind == "NameError":
        return "There's still a ___ to fill in on this line."
    if kind == "IndentationError" or kind == "TabError":
        return "The spaces at the start of the line don't line up. Lines inside a def, if or for go 4 spaces in, all by the same amount."
    if kind == "SyntaxError":
        if "was never closed" in msg:
            return f"The bracket {msg.split()[0]} was opened here and never closed."
        if "expected ':'" in msg:
            return "This line needs a colon at the end. def, if, else, for, while, with, try and except lines all end in one."
        if "Maybe you meant '=='" in msg:
            return "One = stores a value. Two == compares. In an if, you want ==."
        if "unterminated string" in msg:
            return "A string was started with a quote and never finished with the same quote."
        if "perhaps you forgot a comma" in msg.lower():
            return "Two things sit side by side with nothing between them. Usually a missing comma."
        return f"Python can't read this line: {msg}. Check the end of the line above too, since a missing bracket often shows up one line late."
    if kind == "NameError" or kind == "UnboundLocalError":
        m = re.search(r"'([^']+)'", msg)
        name = m.group(1) if m else "that name"
        if kind == "UnboundLocalError":
            return f"`{name}` is used before it has a value inside this function. Set it to a starting value first."
        close = difflib.get_close_matches(name, _names(ns), 1)
        return f"Python doesn't know the name `{name}`." + (f" Did you mean `{close[0]}`?" if close else " Is it spelled right, and defined above this line? If it's text, it needs quotes.")
    if kind == "KeyError":
        return f"The dictionary has no key {msg}. Use .get({msg}) if it might be missing."
    if kind == "IndexError":
        return "That position doesn't exist: the list is shorter than you think. Counting starts at 0."
    if kind == "AttributeError":
        if "'ThinkingBlock'" in msg:
            return "Claude's replies can start with a thinking block, which has no text. Loop over reply.content and keep the blocks where type == \"text\"."
        if "'NoneType'" in msg:
            return "Something here is None, so it has no fields. A function that forgot to `return` gives back None."
        if "'dict' object" in msg:
            return f'This is a dictionary, so use square brackets: thing["{msg.split(chr(39))[-2]}"], not a dot.'
        if "'list' object" in msg:
            return "This is a list. Pick one item first (things[0]) or loop over it with for."
        return f"{msg}. Check the spelling of the part after the dot."
    if kind == "TypeError":
        if "'NoneType'" in msg:
            return f"One of these values is None ({msg}). Use `value or 0` when None should count as zero."
        if "not subscriptable" in msg:
            return f"Square brackets don't work here ({msg}). For an object, use a dot instead: thing.name."
        if "missing" in msg and "argument" in msg:
            return f"A function was called without everything it needs: {msg}."
        if "can only concatenate str" in msg or "unsupported operand" in msg:
            return f"Two different types can't be combined like that ({msg}). An f-string is the easy way to mix text and numbers."
        if "unexpected keyword" in msg:
            return f"That function doesn't take an argument with that name: {msg}."
        return f"The types don't fit: {msg}."
    if kind == "ZeroDivisionError":
        return "Something was divided by zero. Check for an empty list first."
    if kind == "RecursionError":
        return "The function keeps calling itself and never stops."
    if kind == "BadRequestError":
        return f"The API would reject this request: {msg}"
    if kind in ("Mismatch", "NeverStops"):
        return msg
    return f"{kind}: {msg}" if msg else kind


def _where(e, filename="<your code>"):
    if isinstance(e, SyntaxError) and e.filename == filename:
        return e.lineno
    line = None
    for frame in traceback.extract_tb(e.__traceback__):
        if frame.filename == filename:
            line = frame.lineno
    return line


def _raw(e):
    lines = traceback.format_exception(type(e), e, e.__traceback__)
    return "".join(ln for ln in lines if "harness.py" not in ln)[-1500:]


def run(code, checks, modules=None):
    """-> {"out": str, "error": None | {...}, "checks": [{"label", "ok", "why", "line"}]}"""
    import fake_anthropic

    fake = fake_anthropic.install(modules if modules is not None else sys.modules)
    fake.script()
    out, found = io.StringIO(), []

    def check(label):
        def keep(fn):
            found.append((label, fn))
            return fn
        return keep

    ns = {"__name__": "__practice__"}
    result = {"out": "", "error": None, "checks": []}
    with contextlib.redirect_stdout(out):
        try:
            exec(compile(code, "<your code>", "exec"), ns)
        except BaseException as e:  # noqa: BLE001 - report everything, SystemExit included
            result["error"] = {"kind": type(e).__name__, "line": _where(e), "plain": explain(e, code, ns), "raw": _raw(e)}
        printed = out.getvalue()
        helpers = dict(check=check, eq=eq, near=near, ok=ok, raises=raises, run_async=run_async, claude=fake,
                       printed=printed, code=code)
        exec(compile(checks, "<checks>", "exec"), {**ns, **helpers} if result["error"] is None else dict(helpers))
        for label, fn in found:
            row = {"label": label, "ok": False, "why": "", "line": None}
            if result["error"] is None:
                fake.script()
                fake.calls.clear()
                try:
                    fn()
                    row["ok"] = True
                except BaseException as e:  # noqa: BLE001
                    row["why"], row["line"] = explain(e, code, ns), _where(e)
                    if not isinstance(e, Mismatch):
                        row["raw"] = _raw(e)
            result["checks"].append(row)
    result["out"] = out.getvalue()[:MAX_OUT]
    return result


# ---- running code to look at it, rather than to mark it ----
MAX_STEPS = 300
FILES = {"<your code>": "code", "<example>": "example"}


def _short(v):
    try:
        s = repr(v)
    except Exception:  # noqa: BLE001 - a half-built object can fail to describe itself
        s = f"<{type(v).__name__}>"
    return s if len(s) <= 120 else s[:117] + "..."


def _vars(frame):
    skip = (type(sys), type, type(show))
    names = frame.f_locals if frame.f_code.co_name != "<module>" else frame.f_globals
    return {k: _short(v) for k, v in dict(names).items()
            if not k.startswith("_") and k not in ("claude", "anthropic") and not isinstance(v, skip)}


class Recorder:
    """Notes every line as it's about to run, and what each name holds at that moment."""

    def __init__(self, out):
        self.out, self.steps, self.full, self.last = out, [], False, {}

    def note(self, frame, kind, value=None):
        if len(self.steps) >= MAX_STEPS:
            self.full = True
            return
        now = _vars(frame)
        before = self.last.get(id(frame), {})
        fn = frame.f_code.co_name
        self.steps.append({"src": FILES[frame.f_code.co_filename], "line": frame.f_lineno, "kind": kind,
                           "fn": None if fn == "<module>" else fn, "vars": now,
                           "changed": [k for k in now if before.get(k) != now[k]],
                           "value": value, "out": len(self.out.getvalue())})
        self.last[id(frame)] = now

    def trace(self, frame, event, arg):
        if self.full or frame.f_code.co_filename not in FILES or frame.f_code.co_name in ("<genexpr>", "<lambda>"):
            return None
        if event == "line":
            self.note(frame, "line")
        elif event == "return" and frame.f_code.co_name not in ("<module>",) and not frame.f_code.co_name[0].isupper():
            self.note(frame, "return", _short(arg))
            self.last.pop(id(frame), None)
        elif event == "exception":
            self.note(frame, "error", f"{arg[0].__name__}: {arg[1]}"[:200])
        return self.trace


def play(code, example="", trace=False, modules=None):
    """Run code, then an example that uses it. Nothing is marked.

    -> {"out", "error": None | {..., "src"}, "steps", "full"}
    """
    import fake_anthropic

    fake = fake_anthropic.install(modules if modules is not None else sys.modules)
    fake.script()
    out = io.StringIO()
    seen = Recorder(out)
    result = {"out": "", "error": None, "steps": seen.steps, "full": False}
    ns = {"__name__": "__practice__", "claude": fake}
    real_run, asyncio.run = asyncio.run, lambda coro, **_: run_async(coro)[0]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            for name, src in (("<your code>", code), ("<example>", example)):
                try:
                    ready = compile(src, name, "exec")
                    if trace:
                        sys.settrace(seen.trace)
                    exec(ready, ns)
                except BaseException as e:  # noqa: BLE001
                    sys.settrace(None)
                    result["error"] = {"kind": type(e).__name__, "line": _where(e, name), "src": FILES[name],
                                       "plain": explain(e, src, ns), "raw": _raw(e)}
                    break
                finally:
                    sys.settrace(None)
    finally:
        asyncio.run = real_run
    result["out"], result["full"] = out.getvalue()[:MAX_OUT], seen.full
    return result


def run_json(code, checks):
    return json.dumps(run(code, checks))


def play_json(code, example="", trace=False):
    return json.dumps(play(code, example, trace))
