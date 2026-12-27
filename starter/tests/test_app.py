from fastapi.testclient import TestClient

from course_coach.app import app


def test_home_says_hello():
    r = TestClient(app).get("/")
    assert r.status_code == 200
    assert "Course Coach" in r.text


def test_health_counts_usage_rows():
    r = TestClient(app).get("/health")
    assert r.json() == {"ok": True, "llm_calls_logged": 0}
