"""A practice stand-in for the `anthropic` package. No network, no key, no cost.

It copies the shapes of the real SDK (names, fields, errors) that the exercises use, and
replies from a script. ../tests/test_practice.py compares its fields with the installed SDK,
so it can't drift without a test going red.
"""

import copy
import itertools
import types

LIMIT = 30
calls = []  # every messages.create(...) you made, newest last
_script = []
_ids = itertools.count(1)


class _Obj:
    """Dot-access object, like the SDK's response objects."""

    def __init__(self, **fields):
        self.__dict__.update(fields)

    def __repr__(self):
        inside = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items() if v is not None)
        return f"{type(self).__name__}({inside})"


class TextBlock(_Obj): ...


class ToolUseBlock(_Obj): ...


class ThinkingBlock(_Obj): ...


class Usage(_Obj): ...


class Message(_Obj): ...


class ModelInfo(_Obj): ...


# ---- errors ----
class APIError(Exception): ...


class APIStatusError(APIError):
    def __init__(self, message="", status_code=500):
        super().__init__(message)
        self.message, self.status_code = message, status_code


class BadRequestError(APIStatusError): ...


class AuthenticationError(APIStatusError): ...


class RateLimitError(APIStatusError): ...


class InternalServerError(APIStatusError): ...


def fail(status):
    """Script a failure: fail(429), fail(529), fail(400)."""
    kind = {400: BadRequestError, 401: AuthenticationError, 429: RateLimitError}.get(status, InternalServerError)
    word = {400: "invalid_request_error", 401: "authentication_error", 429: "rate_limit_error", 529: "overloaded_error"}
    return kind(f"Error code: {status} - {word.get(status, 'api_error')}", status)


# ---- building replies ----
def text(words, citations=None):
    return TextBlock(type="text", text=words, citations=citations)


def tool_use(name, input, id=None):
    return ToolUseBlock(type="tool_use", id=id or f"toolu_{next(_ids):02d}", name=name, input=input)


def reply(*content, stop_reason=None, input_tokens=12, output_tokens=8, cache_write=None, cache_read=None):
    blocks = [text(c) if isinstance(c, str) else c for c in content]
    if stop_reason is None:
        stop_reason = "tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn"
    return Message(
        id=f"msg_{next(_ids):02d}", type="message", role="assistant", model=None, content=blocks,
        stop_reason=stop_reason, stop_sequence=None,
        usage=Usage(input_tokens=input_tokens, output_tokens=output_tokens,
                    cache_creation_input_tokens=cache_write, cache_read_input_tokens=cache_read),
    )


def script(*replies):
    """Queue up what the practice Claude says next, and forget earlier calls."""
    _script[:] = [reply(r) if isinstance(r, str) else r for r in replies]
    calls.clear()


def _get(block, key):
    return block.get(key) if isinstance(block, dict) else getattr(block, key, None)


def _validate(kw):
    missing = [k for k in ("max_tokens", "messages", "model") if k not in kw]
    if missing:
        raise TypeError("Missing required arguments; messages.create() needs " + ", ".join(repr(m) for m in missing))
    msgs = kw["messages"]
    if not isinstance(msgs, list) or not msgs:
        raise BadRequestError("Error code: 400 - messages: at least one message is required", 400)
    for i, m in enumerate(msgs):
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") or "content" not in m:
            raise BadRequestError(f"Error code: 400 - messages.{i}: needs 'role' (user or assistant) and 'content'", 400)
        blocks = m["content"] if isinstance(m["content"], list) else []
        wanted = {_get(b, "id") for b in blocks if _get(b, "type") == "tool_use"}
        if m["role"] == "assistant" and wanted:
            after = msgs[i + 1]["content"] if i + 1 < len(msgs) else []
            got = {_get(b, "tool_use_id") for b in after if _get(b, "type") == "tool_result"} if isinstance(after, list) else set()
            if wanted - got:
                raise BadRequestError(
                    f"Error code: 400 - messages.{i + 1}: `tool_use` ids were found without `tool_result` blocks "
                    f"immediately after: {', '.join(sorted(wanted - got))}", 400)


class NeverStops(BaseException):
    """BaseException, so an exercise's own `except Exception` can't swallow it."""


class _Messages:
    def create(self, **kw):
        if len(calls) >= LIMIT:
            raise NeverStops(f"Your loop has called Claude {LIMIT} times without stopping. Something inside it has to return.")
        _validate(kw)
        calls.append({k: copy.copy(v) for k, v in kw.items()})
        nxt = _script.pop(0) if _script else reply("Hello from the practice Claude.")
        if isinstance(nxt, Exception):
            raise nxt
        nxt.model = kw["model"]
        return nxt


class _Models:
    ids = ["claude-opus-5-6", "claude-sonnet-5-6", "claude-haiku-5-5"]

    def list(self):
        return [ModelInfo(id=i, display_name=i.replace("-", " ").title(), type="model") for i in self.ids]


class Anthropic:
    def __init__(self, api_key=None, max_retries=2):
        self.messages, self.models = _Messages(), _Models()


def install(modules):
    """Make `import anthropic` find this module."""
    mod = types.ModuleType("anthropic")
    mod.__dict__.update({k: v for k, v in globals().items() if not k.startswith("__")})
    modules["anthropic"] = mod
    return mod
