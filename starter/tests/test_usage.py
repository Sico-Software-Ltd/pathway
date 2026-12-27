import pytest

from course_coach.db import connect, record_usage


def test_record_usage_round_trip():
    with connect() as conn:
        record_usage(conn, feature="test", model="m", input_tokens=10, output_tokens=5)
        row = conn.execute("SELECT * FROM llm_usage").fetchone()
    assert row["input_tokens"] == 10
    assert row["cache_read_input_tokens"] == 0


@pytest.mark.skip(reason="TODO(dev-setup): write this once cost_usd() exists")
def test_cost_includes_cache_tokens():
    """Cache reads and writes must be priced differently from plain input."""
