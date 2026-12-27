"""Says what each line of some Python does, in plain English.

It works from the code's structure (Python's own `ast` module), not from a list of known
answers, so it can read your half-finished attempt as well as a model answer. Each line also
names the ideas it uses, which link to concepts.py.
"""

import ast
import json


def _list(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _q(s):
    s = " ".join(s.split())
    return f"`{s if len(s) <= 60 else s[:57] + '...'}`"


OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%", ast.Pow: "**", ast.FloorDiv: "//",
       ast.BitAnd: "&", ast.BitOr: "|"}
COMPARE = {ast.Eq: "equals", ast.NotEq: "isn't equal to", ast.Lt: "is less than", ast.LtE: "is at most",
           ast.Gt: "is more than", ast.GtE: "is at least", ast.In: "is in", ast.NotIn: "isn't in",
           ast.Is: "is", ast.IsNot: "isn't"}
ERRORS = {"ValueError": "a bad value", "KeyError": "a missing key", "TimeoutError": "something taking too long",
          "PermissionError": "something not allowed", "Exception": "almost any error", "RuntimeError": "a general failure"}
# Calls worth their own words: name -> (what it gives, idea)
CALLS = {
    "len": ("how many items are in {0}", "len"),
    "str": ("{0} as text", "convert"),
    "int": ("{0} as a whole number, decimals cut off", "convert"),
    "list": ("a new list made from {0}", "list"),
    "set": ("a set made from {0}, so repeats disappear", "set"),
    "Path": ("the file path {0}", "path"),
    "urlparse": ("{0}, taken apart into its pieces", "url"),
    "dict": ("a copy of {0}", "dict"),
    "sum": ("the total of {0}", "sum"),
    "round": ("{0} rounded", "round"),
    "print": ("", "print"),
    "sorted": ("{0} as a list, in order", "sorted"),
    "isinstance": ("whether {0} is of type {1}", "isinstance"),
    "range": ("the whole numbers counted out by range", "range"),
    "enumerate": ("each item of {0} with its position", "enumerate"),
    "zip": ("the items of {0} and {1}, paired up", "zip"),
    "min": ("the smallest of {all}", "minmax"),
    "max": ("the largest of {all}", "minmax"),
    "all": ("whether every one of {0} is true", "anyall"),
    "any": ("whether at least one of {0} is true", "anyall"),
}
METHODS = {
    "get": ("the value for {0} in {self}, or {1} if it isn't there", "dict-get"),
    "items": ("every key and value in {self}", "dict-items"),
    "append": ("", "append"),
    "add": ("", "set"),
    "join": ("one string: {0}, glued together with {self} between them", "join"),
    "split": ("{self} cut into a list of words", "split"),
    "replace": ("{self} with every {0} swapped for {1}", "replace"),
    "endswith": ("whether {self} ends with {0}", "endswith"),
    "startswith": ("whether {self} starts with {0}", "endswith"),
    "encode": ("{self} as raw bytes", "hash"),
    "hexdigest": ("the fingerprint as text", "hash"),
    "setdefault": ("the value for {0} in {self}, storing {1} there first if it's new", "setdefault"),
    "resolve": ("the real, full path of {self}", "path"),
    "is_relative_to": ("whether {self} sits inside {0}", "path"),
}
DOTTED = {
    "json.load": ("the JSON read from {0}, as Python data", "json"),
    "json.loads": ("the JSON text {0}, as Python data", "json"),
    "json.dumps": ("{0} written out as JSON text", "json"),
    "re.sub": ("{2} with every match of the pattern swapped for {1}", "regex"),
    "re.findall": ("a list of every match of the pattern in {1}", "regex"),
    "hashlib.sha256": ("a fingerprint of {0}", "hash"),
    "math.comb": ("how many ways there are to pick {1} from {0}", "comb"),
    "inspect.signature": ("the list of arguments {0} takes", "inspect"),
    "asyncio.gather": ("the results of everything passed in, run at the same time", "gather"),
    "asyncio.sleep": ("a pause that lets other work carry on", "await"),
    "anthropic.Anthropic": ("a client: the object you talk to Claude through", "client"),
    "client.messages.create": ("Claude's reply to these messages", "create"),
    "client.models.list": ("the models your key can use", "client"),
    "sys.exit": ("", "exit"),
}


class Reader:
    def __init__(self, code):
        self.code = code
        self.rows = []
        self.ideas = []
        self.said = set()

    def once(self, key, text):
        """A fact worth saying the first time only."""
        if key in self.said:
            return ""
        self.said.add(key)
        return text

    def use(self, *ids):
        for i in ids:
            if i not in self.ideas:
                self.ideas.append(i)

    def src(self, node):
        return _q(ast.get_source_segment(self.code, node) or ast.unparse(node))

    # ---- expressions: a short phrase for each ----
    def say(self, n):
        kind = type(n).__name__
        fn = getattr(self, "x_" + kind, None)
        if fn:
            return fn(n)
        for child in ast.iter_child_nodes(n):
            if isinstance(child, ast.expr):
                self.say(child)
        return self.src(n)

    def x_Name(self, n):
        return f"`{n.id}`"

    def x_Constant(self, n):
        if n.value is None or isinstance(n.value, bool):
            return f"`{n.value}`"
        if n.value is ...:
            self.use("ellipsis")
            return "nothing yet"
        if n.value == "":
            return "an empty string"
        text = ast.get_source_segment(self.code, n) or ""
        if isinstance(n.value, (int, float)) and "_" in text:
            self.use("underscores")
        if text[:1] == "r":
            self.use("raw-string")
        return self.src(n)

    def x_JoinedStr(self, n):
        self.use("fstring")
        parts = [v for v in n.values if isinstance(v, ast.FormattedValue)]
        for p in parts:
            self.say(p.value)
            if p.format_spec:
                self.use("fformat")
        if not parts:
            return "a piece of text"
        names = [_q(ast.unparse(p.value)) for p in parts]
        return f"text with {_list(names)} dropped in"

    def x_Dict(self, n):
        self.use("dict")
        for v in n.values:
            self.say(v)
        for k in n.keys:
            if k is not None:
                self.say(k)
        if not n.keys:
            return "an empty dictionary"
        named = [ast.unparse(k).replace("'", '"') for k in n.keys if k is not None]
        if None in n.keys:
            self.use("dict-copy")
            whole = ast.unparse(n.values[n.keys.index(None)])
            return f"a copy of `{whole}`" + (f" with {_list(f'`{k}`' for k in named)} changed" if named else "")
        return f"a dictionary with {'the key' if len(named) == 1 else 'the keys'} {_list(f'`{k}`' for k in named[:5])}"

    def x_List(self, n):
        self.use("list")
        if not n.elts:
            return "an empty list"
        inside = [self.say(e) for e in n.elts]
        return f"a list holding {inside[0]}" if len(inside) == 1 else f"a list of {len(inside)} things"

    def x_Set(self, n):
        self.use("set")
        return f"a set holding {_list(self.say(e) for e in n.elts)}" if len(n.elts) < 6 else f"a set of {len(n.elts)} things"

    def x_Tuple(self, n):
        self.use("tuple")
        return "the pair " * (len(n.elts) == 2) + _list(self.say(e) for e in n.elts)

    def x_Attribute(self, n):
        self.use("dot")
        if n.attr == "__name__":
            self.use("function-facts")
            return f"the name of {self.say(n.value)}, as text"
        if n.attr == "__doc__":
            self.use("function-facts")
            return f"the docstring of {self.say(n.value)}"
        self.say(n.value)
        return self.src(n)

    def x_Subscript(self, n):
        whole = self.say(n.value)
        if isinstance(n.slice, ast.Slice):
            self.use("slice")
            a, b = n.slice.lower, n.slice.upper
            for part in (a, b):
                if part:
                    self.say(part)
            if a is None and isinstance(b, ast.UnaryOp):
                return f"{whole} without its last {_q(ast.unparse(b.operand))}"
            if a is None:
                return f"the first {_q(ast.unparse(b))} of {whole}"
            if b is None:
                return f"{whole} from position {_q(ast.unparse(a))} onwards"
            return f"the part of {whole} from {_q(ast.unparse(a))} up to, not including, {_q(ast.unparse(b))}"
        if isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, int):
            self.use("index")
            spot = {0: "first", 1: "second", -1: "last"}.get(n.slice.value, f"number {n.slice.value}")
            return f"the {spot} item of {whole}"
        if isinstance(n.slice, ast.UnaryOp):
            self.use("index")
            return f"the last item of {whole}"
        self.use("lookup")
        spot = self.say(n.slice)
        return f"the {spot} entry of {whole}" if isinstance(n.slice, ast.Constant) else f"the item of {whole} at {spot}"

    def x_BinOp(self, n):
        op, a, b = type(n.op), self.say(n.left), self.say(n.right)
        if op is ast.BitAnd:
            self.use("set-maths")
            return f"what's in both {a} and {b}"
        if op is ast.BitOr:
            self.use("set-maths")
            return f"everything in either {a} or {b}"
        self.use({ast.Pow: "power", ast.Div: "divide"}.get(op, "maths"))
        return self.src(n)

    def x_UnaryOp(self, n):
        inner = self.say(n.operand)
        if isinstance(n.op, ast.Not):
            self.use("truthy")
            return f"{inner} is empty" + self.once("truthy", " (or zero, None or False)")
        return self.src(n)

    def x_BoolOp(self, n):
        parts = [self.test(v) for v in n.values]
        if isinstance(n.op, ast.Or) and not any(isinstance(v, (ast.Compare, ast.BoolOp)) for v in n.values):
            self.use("or-default")
            return f"{self.say(n.values[0])}, or {self.say(n.values[-1])} if that's empty or None"
        self.use("and-or")
        return (" and " if isinstance(n.op, ast.And) else " or ").join(parts)

    def x_Compare(self, n):
        a, op, b = self.say(n.left), n.ops[0], n.comparators[0]
        if isinstance(op, (ast.Is, ast.IsNot)):
            self.use("none")
        elif isinstance(op, (ast.In, ast.NotIn)):
            self.use("in")
        else:
            self.use("compare")
        return f"{a} {COMPARE[type(op)]} {self.say(b)}"

    def verdict(self, n):
        """A value to hand back; a yes/no question reads better spelled out."""
        if isinstance(n, ast.Compare) or (isinstance(n, ast.BoolOp) and any(isinstance(v, (ast.Compare, ast.BoolOp)) for v in n.values)):
            return f"True if {self.test(n)}, otherwise False"
        return self.say(n)

    def test(self, n):
        """A condition, as a phrase that follows 'if'."""
        if isinstance(n, (ast.Name, ast.Attribute, ast.Subscript)):
            self.use("truthy")
            return f"{self.say(n)} has something in it" + self.once("truthy", " (it isn't empty, zero, None or False)")
        if isinstance(n, ast.Call):
            words = self.say(n)
            return words[8:] if words.startswith("whether ") else f"{self.src(n)} says yes"
        return self.say(n)

    def x_IfExp(self, n):
        self.use("if-else-value")
        return f"{self.say(n.body)} if {self.test(n.test)}, otherwise {self.say(n.orelse)}"

    def x_Lambda(self, n):
        self.use("lambda")
        args = _list(f"`{a.arg}`" for a in n.args.args) if n.args.args else "nothing"
        return f"a tiny unnamed function that takes {args} and gives back {self.say(n.body)}"

    def x_Await(self, n):
        self.use("await")
        return f"{self.say(n.value)}, waiting until it's ready"

    def x_Starred(self, n):
        self.use("star")
        return f"each item of {self.say(n.value)}, spread out as separate arguments"

    def _loop(self, gens):
        g = gens[0]
        names = g.target.elts if isinstance(g.target, ast.Tuple) else [g.target]
        words = f"for each {_list(_q(ast.unparse(e)) for e in names)} in {self.over(g.iter)}"
        if isinstance(g.target, ast.Tuple):
            self.use("unpack")
        if g.ifs:
            words += f", but only if {self.test(g.ifs[0])}"
        return words

    def x_ListComp(self, n):
        self.use("listcomp")
        g = n.generators[0]
        if ast.unparse(n.elt) == ast.unparse(g.target) and g.ifs:
            return f"a new list: every {self.say(n.elt)} in {self.over(g.iter)} where {self.test(g.ifs[0])}"
        return f"a new list: {self.say(n.elt)} {self._loop(n.generators)}"

    def x_SetComp(self, n):
        self.use("setcomp")
        return f"a new set: {self.say(n.elt)} {self._loop(n.generators)}"

    def x_GeneratorExp(self, n):
        self.use("genexp")
        return f"{self.say(n.elt)} {self._loop(n.generators)}"

    def x_DictComp(self, n):
        self.use("dictcomp")
        return f"a new dictionary: {self.say(n.key)} points to {self.say(n.value)}, {self._loop(n.generators)}"

    def over(self, n):
        """What a loop goes through."""
        if isinstance(n, ast.BoolOp):
            self.use("or-default")
            return f"{self.src(n.values[0])}, or nothing at all if that's None"
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "range":
            self.use("range")
            a = [ast.unparse(x) for x in n.args]
            if len(a) == 1:
                return f"the numbers 0 up to, not including, `{a[0]}`"
            step = f", going up {_q(a[2])} at a time" if len(a) == 3 else ""
            return f"the numbers from {_q(a[0])} up to, not including, {_q(a[1])}{step}"
        return self.say(n)

    def x_Call(self, n):
        name = ast.unparse(n.func)
        args = [self.say(a) for a in n.args]
        for k in n.keywords:
            self.say(k.value)
            self.use("kwargs" if k.arg else "double-star")
        fill = {str(i): a for i, a in enumerate(args)}
        words, idea = None, None
        if name in DOTTED:
            words, idea = DOTTED[name]
        elif name == "set" and not args:
            words, idea = "an empty set", "set"
        elif name in CALLS:
            words, idea = CALLS[name]
        elif isinstance(n.func, ast.Attribute) and n.func.attr in METHODS:
            words, idea = METHODS[n.func.attr]
        if isinstance(n.func, ast.Attribute):
            fill["self"] = self.say(n.func.value)
        if words is None:
            self.use("call")
            return f"whatever {_q(name)} gives back" + (f" for {_list(args)}" if args and len(args) < 4 else "")
        self.use(idea)
        if name == "sorted" or name in ("min", "max"):
            key = next((k for k in n.keywords if k.arg == "key"), None)
            words += f", judged by {self.say(key.value)}" if key else ""
            if any(k.arg == "reverse" for k in n.keywords):
                words += ", biggest first"
            if key:
                self.use("sort-key")
        if isinstance(n.func, ast.Attribute) and n.func.attr == "replace" and isinstance(n.func.value, ast.Call):
            words = "{self}, then every {0} swapped for {1}"
        if isinstance(n.func, ast.Attribute) and n.func.attr == "join" and fill["self"] == "an empty string":
            words = "one string: {0}, glued together with nothing between them"
        if name == "round" and len(args) > 1:
            words = "{0} rounded to {1} decimal places"
        fill["all"] = _list(args) if args else "them"
        if n.func.__class__ is ast.Attribute and n.func.attr == "get":
            fill.setdefault("1", "`None`")
        try:
            return words.format(*args, **{k: v for k, v in fill.items() if not k.isdigit()}) if "{1}" not in words or len(args) > 1 \
                else words.replace("{1}", fill.get("1", "that")).format(*args, **{k: v for k, v in fill.items() if not k.isdigit()})
        except (IndexError, KeyError):
            return self.src(n)

    # ---- statements: one row each ----
    def row(self, node, text, last=None):
        text = " ".join(text.split())
        self.rows.append({"line": node.lineno, "end": last or node.end_lineno, "text": self.cap(text), "ids": self.ideas})
        self.ideas = []

    @staticmethod
    def cap(text):
        return text[:1].upper() + text[1:]

    def body(self, stmts):
        for s in stmts:
            kind = type(s).__name__
            fn = getattr(self, "s_" + kind, None)
            if fn:
                fn(s)
            else:
                self.row(s, f"run {self.src(s)}")

    def _head_end(self, n):
        """The last line of a compound statement's header, before its indented body."""
        return max(n.lineno, n.body[0].lineno - 1) if n.body[0].lineno > n.lineno else n.lineno

    def s_Import(self, n):
        self.use("import")
        names = _list(f"`{a.asname or a.name}`" for a in n.names)
        self.row(n, f"load {names} so this file can use it")

    def s_ImportFrom(self, n):
        self.use("import")
        self.row(n, f"take just {_list(f'`{a.name}`' for a in n.names)} out of `{n.module}`")

    def _def(self, n, word):
        self.use("function")
        a = n.args
        names = [x.arg for x in a.args if x.arg != "self"] + [x.arg for x in a.kwonlyargs]
        for d in a.defaults + [d for d in a.kw_defaults if d]:
            self.use("default")
        if a.kwonlyargs:
            self.use("kwonly")
        if any(x.annotation for x in a.args + a.kwonlyargs) or n.returns:
            self.use("type-hints")
        takes = f" that takes {_list(f'`{x}`' for x in names)}" if names else ""
        if a.vararg:
            self.use("star")
            takes = f" that takes any number of things, collected as `{a.vararg.arg}`"
        if a.kwarg:
            self.use("double-star")
            takes = f" that takes any named arguments, collected in a dictionary called `{a.kwarg.arg}`"
        if a.args and a.args[0].arg == "self":
            self.use("self")
            word = "method" if word == "function" else word
        if n.name == "__init__":
            self.use("init")
            self.row(n, f"setup: this runs by itself each time a new one is made{takes.replace(" that takes", ", and takes")}", self._head_end(n))
            return
        for d in n.decorator_list:
            self.use("decorator")
            self.rows.append({"line": d.lineno, "end": d.lineno, "ids": self.ideas,
                              "text": f"Pass the function below through `{ast.unparse(d)}` as soon as it's defined"})
            self.ideas = ["function"]
        self.row(n, f"define a {word} called `{n.name}`{takes}" + self.once("def", ". The indented lines run when it's called, not now"), self._head_end(n))

    def s_FunctionDef(self, n):
        self._def(n, "function")
        self.body(n.body)

    def s_AsyncFunctionDef(self, n):
        self.use("async-def")
        self._def(n, "function that can pause and wait")
        self.body(n.body)

    def s_ClassDef(self, n):
        self.use("class")
        self.row(n, f"describe a new kind of object called `{n.name}`: what it remembers and what it can do", self._head_end(n))
        self.body(n.body)

    def s_Return(self, n):
        self.use("return")
        self.row(n, f"hand back {self.verdict(n.value) if n.value else 'nothing'}" + self.once("return", ". The function ends here"))

    def s_Assign(self, n):
        value, t = self.verdict(n.value), n.targets[0]
        if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple):
            self.use("unpack")
            pairs = [f"`{ast.unparse(a)}` to {self.say(b)}" for a, b in zip(t.elts, n.value.elts)]
            self.row(n, f"set {_list(pairs)}, in one go")
        elif isinstance(t, ast.Tuple):
            self.use("unpack")
            self.row(n, f"set {_list(f'`{ast.unparse(e)}`' for e in t.elts)} in one go, from {value}")
        elif isinstance(t, ast.Subscript):
            self.use("lookup")
            for part in (t.value, t.slice):
                self.say(part)
            self.row(n, f"store {value} in {self.src(t.value)}, under {self.src(t.slice)}")
        elif isinstance(t, ast.Attribute):
            self.use("self")
            self.row(n, f"remember {value} on this object, as {self.src(t)}")
        elif isinstance(n.value, ast.BoolOp) or isinstance(n.value, ast.Compare):
            self.use("assign")
            self.row(n, f"`{ast.unparse(t)}` becomes {value if value.count(' ') < 14 else 'the answer to ' + self.src(n.value)}")
        else:
            self.use("assign")
            self.row(n, f"`{ast.unparse(t)}` becomes {value}")

    def s_AugAssign(self, n):
        self.use("plus-equals")
        self.row(n, f"add {self.say(n.value)} to `{ast.unparse(n.target)}`" if isinstance(n.op, ast.Add)
                 else f"update `{ast.unparse(n.target)}` using {self.say(n.value)}")

    def s_Expr(self, n):
        v = n.value
        if isinstance(v, ast.Constant) and isinstance(v.value, str):
            self.use("docstring")
            return self.row(n, "a docstring: a note saying what this does. Tools can read it too")
        if isinstance(v, ast.Constant) and v.value is ...:
            self.use("ellipsis")
            return self.row(n, "a placeholder: this does nothing yet")
        if isinstance(v, ast.Call):
            name = ast.unparse(v.func)
            args = [self.say(a) for a in v.args]
            for k in v.keywords:
                self.say(k.value)
                self.use("kwargs" if k.arg else "double-star")
            last = v.func.attr if isinstance(v.func, ast.Attribute) else name
            if name == "print":
                self.use("print")
                err = any(k.arg == "file" for k in v.keywords)
                if err:
                    self.use("stderr")
                return self.row(n, f"print {_list(args) if args else 'a blank line'}" + (" to the error channel" if err else ""))
            if last == "append" and len(args) == 1:
                self.use("append")
                self.say(v.func.value)
                return self.row(n, f"add {args[0]} to the end of {self.src(v.func.value)}")
            if last == "add" and len(args) == 1:
                self.use("set")
                return self.row(n, f"put {args[0]} in {self.src(v.func.value)}. If it's already there, nothing changes")
            if last == "script":
                self.use("script")
                return self.row(n, "tell the practice Claude what to say next")
            if name == "sys.exit":
                self.use("exit")
                return self.row(n, f"stop the program with exit code {args[0] if args else '0'}")
            self.use("call")
            return self.row(n, f"call {_q(name)}" + (f" with {_list(args + [f'`{k.arg}`' for k in v.keywords if k.arg])}" if args or v.keywords else ""))
        self.row(n, f"work out {self.say(v)}")

    def s_If(self, n, word="if"):
        self.use("if")
        if word == "elif":
            self.use("else")
        self.row(n, f"{'only' if word == 'if' else 'otherwise,'} if {self.test(n.test)}, do the indented lines", self._head_end(n))
        self.body(n.body)
        if len(n.orelse) == 1 and isinstance(n.orelse[0], ast.If) and self.code.splitlines()[n.orelse[0].lineno - 1].lstrip().startswith("elif"):
            self.s_If(n.orelse[0], "elif")
        elif n.orelse:
            self._word(n.body[-1].end_lineno, "else", "in every other case, do these lines instead", "else")
            self.body(n.orelse)

    def _word(self, after, word, text, idea):
        lines = self.code.splitlines()
        for i in range(after, len(lines)):
            if lines[i].lstrip().startswith(word):
                self.rows.append({"line": i + 1, "end": i + 1, "text": text[:1].upper() + text[1:], "ids": [idea]})
                return

    def s_For(self, n):
        self.use("for")
        what = self.over(n.iter)
        if isinstance(n.target, ast.Tuple):
            self.use("unpack")
            names = _list(f"`{ast.unparse(e)}`" for e in n.target.elts)
            text = f"go through {what}. Each time round, {names} hold the current ones"
        else:
            text = f"go through {what}, one at a time, calling the current one `{ast.unparse(n.target)}`"
        self.row(n, text, self._head_end(n))
        self.body(n.body)

    def s_While(self, n):
        self.use("while")
        forever = isinstance(n.test, ast.Constant) and n.test.value is True
        self.row(n, "repeat the indented lines until something inside says stop (`return` or `break`)" if forever
                 else f"repeat the indented lines for as long as {self.test(n.test)}", self._head_end(n))
        self.body(n.body)

    def s_Break(self, n):
        self.use("break")
        self.row(n, "stop this loop now and carry on after it")

    def s_Continue(self, n):
        self.use("break")
        self.row(n, "skip the rest of this round and start the next one")

    def s_Pass(self, n):
        self.use("ellipsis")
        self.row(n, "do nothing. Python needs a line here")

    def s_Try(self, n):
        self.use("try")
        self.row(n, "try these lines. If one of them fails, jump to the matching `except` instead of crashing", self._head_end(n))
        self.body(n.body)
        for h in n.handlers:
            self.use("except")
            kinds = [ast.unparse(e) for e in (h.type.elts if isinstance(h.type, ast.Tuple) else [h.type])] if h.type else ["Exception"]
            words = " or ".join(f"`{k}`" + (f" ({ERRORS[k]})" if k in ERRORS else "") for k in kinds)
            self.row(h, f"if it failed with {words}, do this" + (f". The error itself is called `{h.name}`" if h.name else ""), self._head_end(h))
            self.body(h.body)

    def s_Raise(self, n):
        if n.exc is None:
            self.use("reraise")
            return self.row(n, "pass the same error on, as if we'd never caught it")
        self.use("raise")
        kind = ast.unparse(n.exc.func) if isinstance(n.exc, ast.Call) else ast.unparse(n.exc)
        inside = [self.say(a) for a in n.exc.args] if isinstance(n.exc, ast.Call) else []
        self.row(n, f"stop here and report a `{kind}`" + (f", saying {inside[0]}" if inside else ""))

    def s_With(self, n):
        self.use("with")
        it = n.items[0]
        name = f", calling it `{ast.unparse(it.optional_vars)}`" if it.optional_vars else ""
        self.row(n, f"open {self.src(it.context_expr)}{name}, and close it after the indented lines whatever happens", self._head_end(n))
        self.body(n.body)


def _walk(tree, code):
    r = Reader(code)
    r.body(tree.body)
    return sorted(r.rows, key=lambda x: x["line"])


def read(code):
    """-> {"rows": [{"line", "end", "text", "ids"}], "error": None | {"line", "text"}}"""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"rows": [], "error": {"line": e.lineno, "text": e.msg}}
    rows = []
    try:
        rows = _walk(tree, code)
    except Exception:  # something the reader hasn't met: read what it can, one statement at a time
        for stmt in tree.body:
            try:
                rows += _walk(ast.Module([stmt], []), code)
            except Exception:
                rows.append({"line": stmt.lineno, "end": stmt.end_lineno, "text": "This one is beyond me. Ask Claude about it", "ids": []})
    return {"rows": rows, "error": None}


def read_json(code):
    return json.dumps(read(code))
