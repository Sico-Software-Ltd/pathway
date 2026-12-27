"""Claude calls. Mission 1 (dev-setup) is yours: finish the TODOs below.

Every call should end up as one row in llm_usage (see db.record_usage).
"""

from course_coach.config import settings

# TODO(dev-setup): type in the per-million-token prices for the ONE model you use, from
# https://platform.claude.com/docs/en/about-claude/pricing
# Price cache writes and cache reads separately from plain input.
# LATER(dev-extract): replace this dict with data/prices.json, written by the pricing-page
# extractor you build in the structured extraction mission.
PRICES_PER_MTOK: dict[str, dict[str, float]] = {}


def available_models() -> set[str]:
    """TODO(dev-setup): return the model IDs from the Models API (client.models.list()).

    Use it at startup to fail fast if settings.model isn't one of them, so no model ID
    is ever copied by hand.

    Python you'll need:
        import anthropic
        client = anthropic.Anthropic()            # reads ANTHROPIC_API_KEY from the environment
        for m in client.models.list():            # the SDK fetches every page for you
            print(m.id)
        names = {x.id for x in things}            # set comprehension: build a set in one line
    """
    raise NotImplementedError


def cost_usd(model: str, usage) -> float | None:
    """TODO(dev-setup): compute cost from a response's usage object.

    Return None when the model has no price entry, so a missing price is visible
    rather than silently counted as zero.

    Python you'll need:
        price = some_dict.get(key)                # None if the key is missing (no KeyError)
        if price is None:
            return None
        n = obj.some_field or 0                   # treat None as 0 (cache fields can be None)
        dollars = tokens / 1_000_000 * per_mtok   # underscores in numbers are just for reading

    Test it without calling the API: a fake usage object is enough.
        from types import SimpleNamespace
        usage = SimpleNamespace(input_tokens=1000, output_tokens=200,
                                cache_creation_input_tokens=0, cache_read_input_tokens=500)
    """
    raise NotImplementedError


def ask(prompt: str, *, feature: str, model: str | None = None) -> str:
    """TODO(dev-setup): your first Messages API call.

    1. Create an anthropic.Anthropic() client (it reads ANTHROPIC_API_KEY).
    2. Call messages.create with model, max_tokens and one user message.
    3. Time it, then record_usage(...) with every usage field and cost_usd(...).
    4. Return the text. Check stop_reason: what should happen on "max_tokens"?

    Python you'll need:
        import time
        start = time.perf_counter()               # a stopwatch; subtract two readings
        ms = int((time.perf_counter() - start) * 1000)

        response = client.messages.create(
            model="...", max_tokens=1024,
            messages=[{"role": "user", "content": "Hello"}],
        )
        response.usage.input_tokens               # dot access on the response object
        response.stop_reason                      # "end_turn", "max_tokens", ...

        text = "".join(b.text for b in response.content if b.type == "text")
        # ^ join the text blocks; skip any other block types

        with connect() as conn:                   # opens the DB, commits and closes for you
            record_usage(conn, feature=feature, model=..., input_tokens=...)
    """
    _ = model or settings.model
    raise NotImplementedError
