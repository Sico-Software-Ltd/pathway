# Python notes

My cheat sheet. `/sprint` adds the syntax I used each session. Grouped by topic, newest at the bottom
of each group. Short examples beat long explanations.

## Basics
```python
name = f"Hello {user}"  # f-string: put variables inside {}
value = d.get("key")  # dict lookup that returns None instead of crashing
n = maybe_none or 0  # use 0 when the value is None (or 0, or "")
```

## Files and resources
```python
with open("data.json") as f:  # `with` closes the file for you, even on errors
    data = json.load(f)
```

## Functions and types
```python
def ask(
    prompt: str, *, feature: str
) -> str:  # after *, arguments must be named: ask("hi", feature="x")
    ...
```

## Collections
```python
ids = [m.id for m in models]  # list comprehension: a list built from a loop
ids = {m.id for m in models}  # same, but a set (no duplicates, fast "in" checks)
```

## Testing (pytest)
```python
def test_something():  # any function named test_* is a test
    assert add(2, 2) == 4  # fails the test if False
```
