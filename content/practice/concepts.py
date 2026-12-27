"""The Python ideas behind the exercises. reader.py links each line of code to these.

what  - what it does, in plain words
why   - when you'd reach for it
trap  - what goes wrong without it, or the mistake people make
demo  - a few lines that run on their own and print something, to change and re-run
"""

C = {}


def c(id, name, what, why, trap, demo):
    assert id not in C, id
    C[id] = {"id": id, "name": name, "what": what, "why": why, "trap": trap, "demo": demo.strip("\n") + "\n"}


# ---- names and values ----
c("assign", "x = value", "Works out the right-hand side, then sticks the name on the left onto the result.",
  "To keep something so a later line can use it.",
  "One = names a value. Two == asks a question. Reading `x = x + 1` as maths makes no sense; read it as “x becomes x + 1”.",
  'total = 5\ntotal = total + 1\nprint(total)')
c("underscores", "1_000_000", "The number 1000000. Python ignores underscores inside numbers.",
  "To read big numbers at a glance.", "Commas don't work: `1,000` is two values, 1 and 0.",
  'print(1_000_000 == 1000000)\nprint(1,000)')
c("maths", "+ - *", "Ordinary arithmetic. + also joins two strings, or two lists.",
  "Any time you need to add up, or join text you already have.",
  "Python won't mix types: \"3\" + 4 is an error, because one is text.",
  'print(2 + 3 * 4)\nprint("ab" + "cd")')
c("divide", "a / b", "Divides, and always gives a decimal: 6 / 2 is 3.0.",
  "For averages, shares and percentages.", "Dividing by zero crashes, so an empty list needs checking first. Use // when you want a whole number.",
  'print(6 / 2)\nprint(7 / 2, 7 // 2)')
c("power", "a ** b", "a multiplied by itself b times. 2 ** 3 is 8.",
  "Doubling waits between retries: 2 ** attempt gives 1, 2, 4, 8.",
  "^ isn't power in Python. It does something else and gives a wrong number without complaining.",
  'for attempt in range(4):\n    print(attempt, 2 ** attempt)')
c("plus-equals", "x += 1", "Adds to what's already in x and stores the result back in x.",
  "Counting, running totals and building text up in a loop.",
  "x has to exist first. Without `x = 0` before the loop you get a NameError.",
  'total = 0\nfor n in [5, 10, 20]:\n    total += n\n    print("so far:", total)')
c("convert", "str(x), int(x)", "Makes a new value of another type: text from a number, a whole number from a decimal.",
  "When something needs text, such as a tool result, or a list position, which must be whole.",
  "int() cuts the decimals off; it doesn't round. int(3.9) is 3.",
  'print(str(42) + "!")\nprint(int(3.9))')
c("round", "round(x, 2)", "Rounds to that many decimal places.",
  "For money and scores you're about to show or compare.",
  "Computers store decimals slightly off, so 0.1 + 0.2 isn't exactly 0.3. Round before comparing.",
  'print(0.1 + 0.2)\nprint(round(0.1 + 0.2, 2))')

# ---- text ----
c("fstring", 'f"Hi {name}"', "Text with holes in it. Anything inside {} is worked out and dropped in.",
  "Building prompts, messages and log lines from values.",
  "Forget the f and you get the braces themselves: `Hi {name}`. Python won't warn you.",
  'name = "Ada"\nprint(f"Hi {name}")\nprint("Hi {name}")')
c("fformat", 'f"{x:.0%}"', "After the colon you say how to show the value: .2f is two decimals, .0% is a percentage, <12 pads to 12 characters.",
  "Tidy tables and readable figures.", "It only changes how the value looks. The value itself is untouched.",
  'score = 0.756\nprint(f"{score:.0%}")\nprint(f"{score:.2f}")\nprint(f"{\'name\':<10}|")')
c("join", '", ".join(items)', "Glues a list of strings into one string. The text before the dot goes between them.",
  "Turning a list into a sentence, or text blocks into one reply.",
  "It reads backwards: the glue comes first. Every item must already be text, or it stops with a TypeError.",
  'words = ["one", "two", "three"]\nprint(", ".join(words))\nprint("".join(words))')
c("split", "text.split()", "Cuts text into a list, at the spaces unless you say otherwise.",
  "Counting words, or cutting a document into pieces.", "It gives a list, not text. Use \" \".join(...) to go back.",
  'print("to be or not".split())\nprint("a,b,c".split(","))')
c("replace", "text.replace(old, new)", "Makes a new string with every match swapped.",
  "Cleaning text before you trust it or show it.",
  "Strings never change in place. Without `text = text.replace(...)` the result is thrown away.",
  'text = "a-b-c"\ntext.replace("-", "+")\nprint(text)\ntext = text.replace("-", "+")\nprint(text)')
c("endswith", "text.endswith(x)", "True if the text finishes with x. startswith checks the front.",
  "Checking a file type or a web address.",
  "Mind the dot: \"evilclaude.com\" ends with \"claude.com\" but not with \".claude.com\".",
  'print("evilclaude.com".endswith("claude.com"))\nprint("evilclaude.com".endswith(".claude.com"))')
c("raw-string", 'r"\\d+"', "An r before the quote tells Python to leave backslashes alone.",
  "Patterns for `re`, which are full of backslashes.",
  "Without it, \\n becomes a new line and \\b a backspace, and your pattern quietly stops matching.",
  'print("a\\nb")\nprint(r"a\\nb")')
c("regex", "re.sub, re.findall", "Search text by pattern rather than exact words. sub swaps matches; findall lists them.",
  "Finding anything with a shape: keys, emails, dates.",
  "[A-Z] is one character from the set; + means one or more. Forget the + and you match a single letter.",
  'import re\ntext = "call 555 or 777"\nprint(re.findall(r"[0-9]+", text))\nprint(re.sub(r"[0-9]+", "#", text))')
c("hash", "sha256(...).hexdigest()", "Turns any bytes into a fixed-length fingerprint. Same input, same fingerprint; change one letter and it's completely different.",
  "To tell whether a prompt or a file has changed.",
  "It works on bytes, not text, so the text needs .encode() first.",
  'import hashlib\nprint(hashlib.sha256("hi".encode()).hexdigest()[:8])\nprint(hashlib.sha256("hi!".encode()).hexdigest()[:8])')

# ---- lists, tuples, sets ----
c("list", "[a, b, c]", "An ordered collection you can add to.",
  "Whenever you have several of something and order matters, like messages in a chat.",
  "A list isn't one of its items. To read a field you first pick an item or loop.",
  'items = ["a", "b"]\nprint(items, len(items))\nprint([] == [])')
c("append", "items.append(x)", "Adds one thing to the end of the list you already have.",
  "Building a list up inside a loop.",
  "It changes the list and gives back None, so `items = items.append(x)` loses your list.",
  'items = []\nitems.append("a")\nitems.append("b")\nprint(items)\nprint(items.append("c"))')
c("index", "items[0]", "Picks one item by position. Counting starts at 0; -1 is the last.",
  "When you know which one you want.", "Asking for a position that doesn't exist stops with an IndexError, so an empty list has no [0].",
  'items = ["a", "b", "c"]\nprint(items[0], items[2], items[-1])')
c("slice", "items[a:b]", "A new list or string: from position a, stopping before b. Leave one out to mean “from the start” or “to the end”.",
  "The first few, all but the last few, or a window onto a long text.",
  "The end isn't included: [0:3] is three items, 0, 1 and 2. And [:-0] is empty, not everything.",
  'letters = "abcdef"\nprint(letters[0:3])\nprint(letters[:-2])\nprint(letters[4:])')
c("len", "len(x)", "How many items, characters or keys there are.",
  "Averages, limits, and checking whether you've reached the end.",
  "The last position is len(x) - 1, because counting starts at 0.",
  'print(len("hello"))\nprint(len([10, 20, 30]))')
c("sum", "sum(numbers)", "Adds everything up. True counts as 1 and False as 0.",
  "Totals, averages and counting how many were right.",
  "It wants numbers. For text, use join.", 'print(sum([1, 2, 3]))\nprint(sum([True, False, True]))')
c("minmax", "min(a, b), max(a, b)", "The smallest or largest of what you give it.",
  "Capping a value: min(position, last) can never go past the end.",
  "An empty list has no smallest, so min([]) is an error.", 'print(min(7, 3))\nprint(max([4, 9, 2]))')
c("anyall", "all(xs), any(xs)", "all: is every one true? any: is at least one true?",
  "Several checks that must all pass.", "all([]) is True. If no checks ran, that says “everything passed”.",
  'print(all([True, False]), any([True, False]))\nprint(all([]))')
c("sorted", "sorted(items)", "A new list in order. The original isn't touched.",
  "Rankings, percentiles, and output that looks the same every time.",
  "items.sort() is different: it changes the list itself and gives back None.",
  'nums = [3, 1, 2]\nprint(sorted(nums))\nprint(nums)')
c("sort-key", "key=...", "A function that says what to judge each item by. Python calls it once per item.",
  "Sorting or picking by a field: cheapest, highest score.",
  "Pass the function itself. `key=scores.get` is right; `key=scores.get()` calls it straight away and fails.",
  'scores = {"a": 2, "b": 9, "c": 5}\nprint(sorted(scores, key=scores.get, reverse=True))\nprint(max(scores, key=scores.get))')
c("tuple", "(a, b)", "A fixed group of values. Unlike a list it can't change, so it can go in a set or be a dictionary key.",
  "Returning two things, or making one key out of two fields.",
  "The comma makes it, not the brackets: `return a, b` is already a tuple.",
  'pair = ("app.py", 12)\nprint(pair[0])\nprint(pair == ("app.py", 12))')
c("unpack", "a, b = pair", "Takes a pair apart and gives each part its own name.",
  "Loops over pairs, and functions that return two things.",
  "The number of names has to match the number of values, or you get a ValueError.",
  'a, b = ("mcp", 0.75)\nprint(a)\nfor name, score in [("x", 1), ("y", 2)]:\n    print(name, score)')
c("set", "{a, b}", "A collection with no order and no repeats. Checking whether something is in it is quick.",
  "Allowed lists, and “have I seen this before?”.",
  "{} is an empty dictionary. An empty set is written set().",
  'seen = set()\nseen.add("a")\nseen.add("a")\nprint(seen, len(seen))')
c("set-maths", "a & b, a | b, a - b", "Compares two sets: & is in both, | is in either, - is in the first but not the second.",
  "Overlap scores, and finding what's missing.",
  "These need sets. On two lists they stop with a TypeError, so convert with set(...) first.",
  'a, b = {1, 2, 3}, {2, 3, 4}\nprint(a & b)\nprint(a | b)\nprint(a - b)')
c("in", "x in things", "True if x is one of them. For a dictionary it looks at the keys; for text, at any part of it.",
  "Allow-lists, missing keys, and spotting words.",
  "Text matches anywhere: \"env\" in \"environment\" is True.",
  'print("a" in {"a", "b"})\nprint("env" in "environment")\nprint("a" not in ["b"])')

# ---- dictionaries ----
c("dict", '{"key": value}', "Pairs each key with a value, so you look things up by name instead of position.",
  "Anything with named parts. Every message and tool you send Claude is one.",
  "Keys that are text need quotes. Without them Python looks for a variable of that name.",
  'price = {"in": 0.10, "out": 0.50}\nprint(price["out"])')
c("lookup", 'd["key"]', "Reads the value stored under a key. With = after it, stores one.",
  "When the key must be there, and it missing would be a bug worth hearing about.",
  "A missing key stops everything with a KeyError. Use .get() if it's allowed to be missing.",
  'd = {"a": 1}\nd["b"] = 2\nprint(d["a"], d)')
c("dict-get", "d.get(key, default)", "Reads a key, and gives you the default (or None) if it isn't there.",
  "When missing is normal: an unknown model, an optional field, a count that hasn't started.",
  "It never complains. If a missing key means something is broken, use d[key] so you find out.",
  'd = {"a": 1}\nprint(d.get("a"), d.get("z"), d.get("z", 0))')
c("dict-items", "d.items()", "Gives each key together with its value, ready to loop over.",
  "Whenever a loop needs both.", "Looping over the dictionary itself gives only the keys.",
  'd = {"a": 1, "b": 2}\nfor key, value in d.items():\n    print(key, value)\nfor key in d:\n    print(key)')
c("dict-copy", '{**d, "k": 1}', "A new dictionary with everything from d, then your changes on top.",
  "Changing one field without touching the original.",
  "Order matters: whatever comes last wins, so put your change after **d. Inner lists are still shared.",
  'd = {"a": 1, "b": 2}\nprint({**d, "b": 9})\nprint(d)')
c("setdefault", "d.setdefault(k, [])", "Gives the value for k. If k is new, it stores the default first.",
  "Grouping: start a list the first time, add to it every time.",
  "Plain d[k].append(x) fails the first time, because there's no list yet.",
  'groups = {}\nfor word in ["apple", "avocado", "bean"]:\n    groups.setdefault(word[0], []).append(word)\nprint(groups)')

# ---- choosing ----
c("if", "if test:", "Runs the indented lines only when the test is true.",
  "Any decision.", "The colon and the indent are how Python knows which lines belong to it.",
  'n = 5\nif n > 3:\n    print("big")\nprint("always")')
c("else", "elif / else", "What to do when the if wasn't true. elif asks another question; else catches everything left.",
  "When exactly one of several things should happen.",
  "Two separate ifs can both run. An if and an elif can't.",
  'n = 2\nif n > 10:\n    print("big")\nelif n > 1:\n    print("medium")\nelse:\n    print("small")')
c("if-else-value", "a if test else b", "Picks one of two values, in one line.",
  "A small choice inside a bigger line.", "It reads out of order: the answer comes first, then the test. For anything longer, use a normal if.",
  'n = 1\nprint("item" if n == 1 else "items")')
c("compare", "== != < >=", "Asks a question about two values. The answer is True or False.",
  "In ifs, and to hand back a yes or no.", "== compares. A single = stores, and in an if it's a SyntaxError.",
  'print(3 == 3, 3 != 3)\nprint("3" == 3)')
c("none", "x is None", "True only when x is None, Python's word for “nothing here”.",
  "Telling “no value” apart from 0 or an empty string, which are real values.",
  "`if not x` treats 0 and None the same. For a price or a count, that hides a real zero.",
  'x = 0\nprint(x is None)\nprint(not x)')
c("truthy", "if items: / if not items:", "Used as a test, empty things count as False: \"\", [], {}, 0 and None. Everything else is True.",
  "Checking whether a list or some text has anything in it.",
  "0 counts as empty too. If 0 is a real answer, ask `is None` instead.",
  'for x in ["", "hi", [], [0], 0, None]:\n    if x:\n        print(repr(x), "counts as True")\n    else:\n        print(repr(x), "counts as False")')
c("or-default", "x or 0", "Gives x, unless x is empty or None. Then it gives the second one.",
  "Fields the API may leave as None, such as cache tokens.",
  "It also replaces 0 and \"\", because those count as empty.",
  'print(None or 0)\nprint(7 or 0)\nfor c in None or []:\n    print("never runs")')
c("and-or", "and, or, not", "Joins tests. and needs both; or needs one; not flips it.",
  "Rules with more than one condition.",
  "and is worked out before or, so add brackets when you mix them. Python stops early: `x is not None and x > 0` never compares None.",
  'x = None\nprint(x is not None and x > 0)\nprint(True or False and False)\nprint((True or False) and False)')
c("isinstance", "isinstance(x, list)", "True if x is that type.",
  "When a value might be text or a list, as message content can be.",
  "`type(x) == list` misses more specific types. isinstance counts them, so TimeoutError is an Exception.",
  'print(isinstance([1], list), isinstance("hi", list))\nprint(isinstance(TimeoutError(), Exception))')

# ---- loops ----
c("for", "for x in items:", "Runs the indented lines once per item. Each time, x is the next one.",
  "Doing the same thing to every item.",
  "A return inside the loop leaves on the first match. Lined up with the for, it waits until the end.",
  'for name in ["a", "b", "c"]:\n    print("now:", name)\nprint("done")')
c("range", "range(n)", "Counts 0, 1, 2 … stopping before n. range(a, b, step) starts and steps where you say.",
  "Trying a few times, or moving through text in jumps.", "The end is never included: range(3) gives 0, 1, 2.",
  'print(list(range(3)))\nprint(list(range(0, 10, 4)))')
c("enumerate", "enumerate(items)", "Gives each item with its position. Starts at 0, or at the number you give it.",
  "When you need to know where you are: ranks, line numbers.",
  "It hands over a pair, so the loop needs two names: `for i, x in ...`.",
  'for i, x in enumerate(["a", "b"]):\n    print(i, x)\nfor i, x in enumerate(["a", "b"], 1):\n    print(i, x)')
c("zip", "zip(a, b)", "Walks two lists side by side, one pair at a time.",
  "Comparing expected with actual, or pairing topics with results.",
  "It stops at the shorter list without telling you, so a missing answer can go unnoticed.",
  'for q, a in zip(["x", "y", "z"], [1, 2]):\n    print(q, a)')
c("while", "while test:", "Repeats for as long as the test holds. `while True:` repeats until a return or break.",
  "When you can't know how many times: an agent runs until Claude stops asking for tools.",
  "Something inside has to change or return, or it never ends.",
  'n = 3\nwhile n > 0:\n    print(n)\n    n -= 1')
c("break", "break, continue", "break leaves the loop now. continue skips to the next item.",
  "Stopping once you've got what you need.", "break only leaves the loop it's directly inside.",
  'for n in range(5):\n    if n == 1:\n        continue\n    if n == 3:\n        break\n    print(n)')
c("listcomp", "[f(x) for x in xs if test]", "Builds a new list in one line: go through xs, keep those that pass, put f(x) in the list.",
  "The “empty list, loop, append” pattern, when each step is short.",
  "Read it from the middle: `for x in xs` first, then the if, then what's kept at the front.",
  'nums = [1, 2, 3, 4]\nprint([n * 10 for n in nums])\nprint([n for n in nums if n > 2])')
c("setcomp", "{f(x) for x in xs}", "The same, but builds a set, so repeats disappear.",
  "Collecting ids you'll check against.", "With a colon inside it's a dictionary instead: {k: v for ...}.",
  'print({len(w) for w in ["a", "b", "cat"]})')
c("dictcomp", "{k: v for ...}", "Builds a dictionary in one line, a key and a value each time round.",
  "Turning one dictionary into another, like groups into averages.",
  "If two rounds make the same key, the later one replaces the earlier.",
  'groups = {"a": [1, 3], "b": [10]}\nprint({k: sum(v) for k, v in groups.items()})')
c("genexp", "sum(f(x) for x in xs)", "Works items out one at a time and feeds them straight to sum, join or min, without making a list.",
  "Inside a function that only needs each item once.", "It's used up after one go. Keep a list if you need it twice.",
  'rows = [{"cost": 2}, {"cost": 5}]\nprint(sum(r["cost"] for r in rows))')

# ---- functions ----
c("function", "def name(inputs):", "Gives some lines a name, so you can run them whenever you like with different inputs.",
  "Anything you'll do twice, or want to test on its own.",
  "Defining isn't running. Nothing happens until you write name(...).",
  'def double(n):\n    return n * 2\n\nprint(double(4))\nprint(double(10))')
c("return", "return x", "Hands a value back to whoever called the function, and stops the function there.",
  "Whenever the caller needs the answer.",
  "print only shows a value on screen. A function with no return gives back None.",
  'def shows(n):\n    print(n * 2)\n\ndef gives(n):\n    return n * 2\n\na = shows(4)\nb = gives(4)\nprint(a, b)')
c("call", "f(x)", "Runs the function with x as its input, and stands in for whatever it hands back.",
  "Using anything somebody wrote: your functions, or a library's.",
  "Without the brackets you're holding the function, not running it. That's useful when you want to pass it around.",
  'def hi():\n    return "hello"\n\nprint(hi())\nprint(callable(hi))')
c("kwargs", "f(name=value)", "Passes an input by name instead of by position.",
  "Functions with many options. Claude's create(...) works this way.",
  "Once you've named one, everything after it must be named too.",
  'def greet(name, mark):\n    return name + mark\n\nprint(greet(mark="!", name="Ada"))')
c("default", "def f(days=30):", "An input you can leave out. If you do, it takes this value.",
  "Sensible settings people rarely change.",
  "Don't use [] or {} as a default: it's made once and shared by every call. Use None and create it inside.",
  'def cost(calls, days=30):\n    return calls * days\n\nprint(cost(2))\nprint(cost(2, days=7))')
c("kwonly", "def f(a, *, b):", "Everything after the * must be passed by name.",
  "When two numbers in a row would be easy to swap by mistake.",
  "Calling f(1, 2) then fails, on purpose. It has to be f(1, b=2).",
  'def price(calls, *, tokens):\n    return calls * tokens\n\nprint(price(2, tokens=100))\ntry:\n    price(2, 100)\nexcept TypeError as e:\n    print("refused:", e)')
c("star", "*args", "In a def, collects any number of inputs. In a call, spreads a list out as separate inputs.",
  "Functions that take “as many as you like”, such as gather.",
  "Forget the * when calling and you pass one list, not its items.",
  'def count(*things):\n    return len(things)\n\nnums = [1, 2, 3]\nprint(count(nums))\nprint(count(*nums))')
c("double-star", "**inputs", "In a call, turns a dictionary into named inputs. In a def, collects named inputs into a dictionary.",
  "Running the tool Claude asked for: its input arrives as a dictionary.",
  "Every key has to match one of the function's input names, or you get a TypeError.",
  'def add(a, b):\n    return a + b\n\ninputs = {"a": 2, "b": 3}\nprint(add(**inputs))')
c("lambda", "lambda r: r[\"cost\"]", "A tiny function with no name. What's after the colon is what it hands back.",
  "Telling min or sorted what to judge by.", "One expression only. If it needs an if or a loop, write a def.",
  'cost = lambda r: r["cost"]\nprint(cost({"cost": 3}))\nrows = [{"cost": 5}, {"cost": 2}]\nprint(min(rows, key=lambda r: r["cost"]))')
c("type-hints", "def f(x: int) -> str:", "Notes about what type each input should be.",
  "Editors and tools read them. MCP turns them into the schema Claude sees.",
  "Python doesn't enforce them. Passing the wrong type still runs, until something breaks.",
  'def log(mission: str, minutes: int = 25):\n    return f"{mission}: {minutes}"\n\nprint(log("evals", "not a number"))\nprint(log.__annotations__)')
c("docstring", '"""What this does."""', "Text on the first line of a function. Python keeps it, attached to the function.",
  "It's the description Claude reads when it chooses between your MCP tools.",
  "A # comment isn't kept: programs can't read it later.",
  'def add(a, b):\n    """Add two numbers."""\n    return a + b\n\nprint(add.__doc__)')
c("function-facts", "fn.__name__", "Facts Python stores on every function: its name, its docstring.",
  "Registering tools without typing the name twice.", "Two underscores on each side, and no brackets after it.",
  'def add(a, b):\n    """Add two numbers."""\n\nprint(add.__name__, "-", add.__doc__)')
c("decorator", "@tool", "Hands the function below to `tool` as soon as it's defined, and keeps whatever tool gives back.",
  "Adding a function to a list, or wrapping it, without changing it. FastAPI and MCP both work this way.",
  "If the decorator forgets to `return fn`, the name ends up as None.",
  'seen = []\n\ndef note(fn):\n    seen.append(fn.__name__)\n    return fn\n\n@note\ndef hello():\n    return "hi"\n\nprint(seen, hello())')
c("inspect", "inspect.signature(fn)", "Reads a function's inputs: their names, type hints and defaults.",
  "Building a tool schema from the function itself, so the two can't disagree.",
  "“No default” is a special marker, `p.empty`. It isn't None, because None could be a real default.",
  'import inspect\n\ndef log(mission: str, minutes: int = 25): ...\n\nfor name, p in inspect.signature(log).parameters.items():\n    print(name, p.annotation, p.default)')
c("ellipsis", "... or pass", "A line that does nothing. Python insists on at least one line inside a def, if or class.",
  "Marking something you'll fill in later.", "A function whose body is ... gives back None, so don't leave it there by accident.",
  'def later(): ...\n\nprint(later())')

# ---- errors ----
c("raise", 'raise ValueError("why")', "Stops here and reports a problem. It travels up through the callers until something catches it.",
  "When carrying on would give a wrong answer.",
  "Returning None instead hides the problem, and it surfaces later somewhere confusing.",
  'def half(n):\n    if n % 2:\n        raise ValueError(f"{n} is odd")\n    return n // 2\n\nprint(half(4))\ntry:\n    half(3)\nexcept ValueError as e:\n    print("caught:", e)')
c("try", "try:", "Runs the indented lines, ready to catch a failure instead of crashing.",
  "Around things that can fail for reasons outside your code: networks, tools, other people's input.",
  "Keep it short. The more lines inside, the less you know about which one failed.",
  'try:\n    print("before")\n    int("abc")\n    print("never gets here")\nexcept ValueError:\n    print("that wasn\'t a number")\nprint("carrying on")')
c("except", "except KindOfError as e:", "Catches only that kind of error. `as e` lets you read it.",
  "Treating failures differently: retry a timeout, but not a bad request.",
  "`except Exception` catches your own typos as well, and hides them. Catch the narrowest kind you can.",
  'for bad in ["x", None]:\n    try:\n        int(bad)\n    except ValueError as e:\n        print("bad value:", e)\n    except TypeError:\n        print("wrong type")')
c("reraise", "raise (on its own)", "Inside an except, passes the same error on.",
  "When you've looked at it and decided it isn't yours to handle.",
  "Leave it out and the error vanishes: the function carries on as if nothing happened.",
  'def f():\n    try:\n        int("x")\n    except ValueError:\n        print("not mine")\n        raise\n\ntry:\n    f()\nexcept ValueError:\n    print("handled further up")')
c("with", "with thing as x:", "Opens something, runs the indented lines, then closes it, even if they fail.",
  "Files, database connections and streams.", "x is closed once you leave the indent, so read what you need inside it.",
  'import io\n\nwith io.StringIO("hello") as f:\n    print(f.read())\nprint(f.closed)')

# ---- objects ----
c("dot", "thing.name", "Reads a part that belongs to an object.",
  "Claude's replies are objects: reply.content, reply.usage.input_tokens.",
  "Dictionaries use [\"name\"] instead. Mixing the two up is the most common slip here.",
  'class Usage:\n    input_tokens = 12\n\nusage = Usage()\nprint(usage.input_tokens)\nprint({"input_tokens": 12}["input_tokens"])')
c("class", "class Name:", "A plan for a kind of object: what each one remembers, and what it can do.",
  "When several functions need to share something that changes, like “has this session read an untrusted page?”.",
  "The class is the plan. You still have to make one: `s = Session()`.",
  'class Counter:\n    def __init__(self):\n        self.n = 0\n\n    def add(self):\n        self.n += 1\n\na, b = Counter(), Counter()\na.add()\na.add()\nprint(a.n, b.n)')
c("init", "def __init__(self):", "Runs by itself each time you make a new object.",
  "Giving every object its starting values.",
  "Anything you don't store on self here disappears when __init__ ends.",
  'class Box:\n    def __init__(self, size):\n        print("making one")\n        self.size = size\n\nprint(Box(3).size)')
c("self", "self.x", "The particular object this method was called on.",
  "Remembering something between one call and the next.",
  "Without `self.` it's an ordinary variable, gone when the method ends.",
  'class Gate:\n    def __init__(self):\n        self.open = False\n\n    def unlock(self):\n        self.open = True\n\ng = Gate()\ng.unlock()\nprint(g.open)')

# ---- libraries ----
c("import", "import json", "Loads somebody else's code so you can use it.",
  "Anything you didn't write yourself. `from x import y` takes only one part.",
  "`import json` means writing json.load(...). `from json import load` means writing load(...).",
  'import math\nfrom math import sqrt\n\nprint(math.sqrt(16), sqrt(16))')
c("json", "json.load, json.dumps", "JSON is text. load and loads turn it into Python data; dumps goes the other way.",
  "Whenever programs talk to each other, including Claude Code calling your hook.",
  "load reads from a file or stream. loads, with an s, reads from a string.",
  'import json\n\ndata = json.loads(\'{"ok": true, "n": null}\')\nprint(data)\nprint(json.dumps(data))')
c("path", "Path(p).resolve()", "A file path that understands folders. resolve() works out every ../ so you see where it really points.",
  "Checking that a file is inside the folder you allow.",
  "Comparing the raw text is unsafe: \"/work/app/../../etc\" starts with \"/work/app\" but isn't in it.",
  'from pathlib import Path\n\nroot = Path("/work/app")\np = root / "../../etc/passwd"\nprint(str(p).startswith("/work/app"))\nprint(p.resolve().is_relative_to(root))')
c("url", "urlparse(url)", "Takes a web address apart: scheme, host, path.",
  "Checking the host before you fetch something.",
  "Looking for \"claude.com\" anywhere in the text would let https://evil.example/claude.com through.",
  'from urllib.parse import urlparse\n\nparts = urlparse("https://evil.example/claude.com")\nprint(parts.scheme, parts.hostname, parts.path)')
c("comb", "math.comb(n, k)", "How many different ways there are to pick k things from n.",
  "Working out how likely a result is by luck alone.", "It counts groups, not orders: picking A then B is the same as B then A.",
  'import math\nprint(math.comb(4, 2))\nprint(math.comb(25, 14))')
c("print", "print(x)", "Shows a value on screen. That's all it does.",
  "Seeing what your code is doing.", "It doesn't hand anything back. A function that prints but doesn't return gives None.",
  'print("a", 1, [2])\nprint("no newline", end=" ")\nprint("after it")')
c("stderr", "file=sys.stderr", "Prints to a second channel, kept for errors, instead of the normal output.",
  "Hooks: Claude Code reads the reason for a block from here.",
  "Plain print goes to the normal output, where a program reading your results would mistake it for one.",
  'import sys\nprint("a result")\nprint("a problem", file=sys.stderr)')
c("exit", "sys.exit(2)", "Stops the program and leaves a number behind. 0 means fine; anything else means something went wrong.",
  "Telling whatever ran you how it went. For a Claude Code hook, 2 means “block this”.",
  "It works by raising SystemExit, so nothing after it runs.",
  'import sys\ntry:\n    sys.exit(2)\nexcept SystemExit as e:\n    print("exit code", e.code)')

# ---- waiting ----
c("async-def", "async def f():", "A function that can pause while it waits, letting others get on.",
  "Network calls: most of their time is spent waiting.",
  "Calling it doesn't run it. You get a promise of a result, and need await to run it.",
  'import asyncio\n\nasync def hello():\n    return "hi"\n\nwaiting = hello()\nprint(type(waiting).__name__)\nprint(asyncio.run(waiting))')
c("await", "await f()", "Runs it, waits for the answer, and lets other work happen meanwhile.",
  "Every call to an async function.",
  "Forget it and you're holding the promise, not the answer. It only works inside an async def.",
  'import asyncio\n\nasync def slow():\n    await asyncio.sleep(1)\n    return "done"\n\nasync def main():\n    print(await slow())\n\nasyncio.run(main())')
c("gather", "asyncio.gather(...)", "Starts several waits at once and gives back all the answers, in the order you asked.",
  "Three searches of a second each take one second, not three.",
  "One failure throws everything away, unless you add return_exceptions=True.",
  'import asyncio\n\nasync def look(name):\n    print("start", name)\n    await asyncio.sleep(1)\n    print("end", name)\n    return name.upper()\n\nasync def main():\n    print(await asyncio.gather(look("a"), look("b")))\n\nasyncio.run(main())')

# ---- Claude ----
c("client", "anthropic.Anthropic()", "Makes the object you talk to Claude through. It finds your API key by itself, from ANTHROPIC_API_KEY.",
  "Once, near the top of the file, then reuse it.",
  "Never type the key into the code. Anyone who sees the file would have it.",
  'import anthropic\n\nclient = anthropic.Anthropic()\nfor m in client.models.list():\n    print(m.id)')
c("create", "client.messages.create(...)", "Sends the whole conversation and waits for one reply.",
  "Every call to Claude. It needs a model, a max_tokens limit and a list of messages.",
  "Claude remembers nothing between calls. If it isn't in messages, it wasn't said.",
  'import anthropic\n\nclaude.script("Hello! I can only see this message.")\nclient = anthropic.Anthropic()\nreply = client.messages.create(\n    model="claude-haiku-5-5", max_tokens=100,\n    messages=[{"role": "user", "content": "Hi"}],\n)\nprint(reply.content[0].text)\nprint(reply.stop_reason, reply.usage.input_tokens)')
c("script", "claude.script(...)", "Only here on the bench: says what the practice Claude will reply next.",
  "Seeing how your code copes with a particular answer.", "The real SDK has nothing like it. Leave it out of your repo.",
  'claude.script("first", "second")\nimport anthropic\nclient = anthropic.Anthropic()\nask = {"model": "claude-haiku-5-5", "max_tokens": 50, "messages": [{"role": "user", "content": "Hi"}]}\nprint(client.messages.create(**ask).content[0].text)\nprint(client.messages.create(**ask).content[0].text)')
