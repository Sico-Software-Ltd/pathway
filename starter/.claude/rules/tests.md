---
paths:
  - "tests/**"
---
# Test conventions
- One behaviour per test; name it `test_<behaviour>`.
- Never call the real Anthropic API in tests. Stub the client or the `ask()` boundary.
- Use the `temp_db` fixture; never touch `course_coach.db`.
