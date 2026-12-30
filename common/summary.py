"""Heuristic overview: likely inputs, outputs and behaviour worth knowing about.

Everything here is inferred from names in the source, so it can miss things or
be wrong (for example if a program redefines ``print``).
"""

from __future__ import annotations

import ast

from visitors.functionandclassdefinitions import parameters

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPES = FUNCTIONS + (ast.ClassDef, ast.Lambda)
LOOPS = (ast.For, ast.AsyncFor, ast.While)

RISKS = {
    "eval": "runs text as Python code, which is dangerous with untrusted input",
    "exec": "runs text as Python code, which is dangerous with untrusted input",
    "os.system": "runs a shell command",
    "os.remove": "deletes a file",
    "os.unlink": "deletes a file",
    "shutil.rmtree": "deletes a whole folder tree",
    "pickle.load": "loads pickled data, which can run code if the data is untrusted",
    "pickle.loads": "loads pickled data, which can run code if the data is untrusted",
    "sys.exit": "ends the program",
    "exit": "ends the program",
}
NETWORK = ("requests.", "urllib.request.", "socket.", "httpx.", "http.client.")


def walk_own(statements: list, skip: tuple = SCOPES):
    """Walk nodes without descending into nested definitions."""
    stack = list(statements)
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, skip):
            stack.extend(ast.iter_child_nodes(node))


def import_aliases(tree: ast.Module) -> dict[str, str]:
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                if n.asname:
                    aliases[n.asname] = n.name
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            for n in node.names:
                aliases[n.asname or n.name] = f"{node.module}.{n.name}"
    return aliases


def full_name(node: ast.expr, aliases: dict) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return "." + ".".join(reversed(parts))  # method on some computed value
    return ".".join([aliases.get(node.id, node.id), *reversed(parts)])


def open_mode(call: ast.Call) -> str:
    mode = call.args[1] if len(call.args) > 1 else next(
        (k.value for k in call.keywords if k.arg == "mode"), None)
    if mode is None:
        return "reading"
    value = mode.value if isinstance(mode, ast.Constant) else None
    if not isinstance(value, str):
        return "a mode decided while the program runs"
    if "+" in value:
        return "reading and writing"
    return "writing" if set(value) & set("wax") else "reading"


def can_leave(loop: ast.While, aliases: dict) -> bool:
    # A break inside a nested loop only leaves that inner loop.
    if any(isinstance(n, ast.Break) for n in walk_own(loop.body, SCOPES + LOOPS)):
        return True
    for node in walk_own(loop.body):
        if isinstance(node, (ast.Return, ast.Raise, ast.Yield)):
            return True
        if isinstance(node, ast.Call) and full_name(node.func, aliases) in ("sys.exit", "exit", "quit"):
            return True
    return False


def summarise(tree: ast.Module) -> dict[str, list[str]]:
    aliases = import_aliases(tree)
    overview, inputs, outputs, notes = [], [], [], []

    functions = [n for n in ast.walk(tree) if isinstance(n, FUNCTIONS)]
    classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    count = len(tree.body)
    overview.append(f"{count} top-level statement{'s' if count != 1 else ''}")
    if functions:
        overview.append("Defines these functions/methods: " + ", ".join(
            f"`{f.name}`" for f in sorted(functions, key=lambda f: f.lineno)))
    if classes:
        overview.append("Defines these classes: " + ", ".join(f"`{c}`" for c in classes))
    definitions = FUNCTIONS + (ast.ClassDef, ast.Import, ast.ImportFrom)
    if all(isinstance(s, definitions) or (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))
           for s in tree.body):
        overview.append("It only defines or imports things; no other top-level actions are visible")

    for function in sorted(functions, key=lambda f: f.lineno):
        name = function.name
        params = parameters(function.args)
        if params:
            inputs.append(f"`{name}` receives: {'; '.join(params)}")
        own = list(walk_own(function.body))
        returns = sorted((n for n in own if isinstance(n, ast.Return) and n.value), key=lambda n: n.lineno)
        for node in returns:
            outputs.append(f"`{name}` can return `{_short(node.value)}` (line {node.lineno})")
        if any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in own):
            notes.append(f"`{name}` is a generator: it produces values one at a time as they are requested")
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name for n in own):
            notes.append(f"`{name}` appears to call itself (recursion)")
        args = function.args
        for default in args.defaults + args.kw_defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                notes.append(f"`{name}` has a changeable default value `{_short(default)}` that is "
                             "shared between calls, a common source of bugs")

    calls = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call)),
                   key=lambda n: (n.lineno, n.col_offset))
    for call in calls:
        name, line = full_name(call.func, aliases), f"(line {call.lineno})"
        if name == "input":
            inputs.append(f"Asks the user to type something {line}")
        elif name == "print":
            outputs.append(f"Prints output {line}; this goes to the screen unless redirected")
        elif name == "open":
            mode = open_mode(call)
            what = f"Opens `{_short(call.args[0])}`" if call.args else "Opens a file"
            entry = f"{what} for {mode} {line}"
            if "reading" in mode or "decided" in mode:
                inputs.append(entry)
            if "writing" in mode:
                outputs.append(entry)
        elif name.endswith((".write", ".writelines", ".write_text", ".write_bytes")):
            outputs.append(f"Writes data using `{_short(call.func)}` {line}")
        elif name.endswith((".read_text", ".read_bytes")):
            inputs.append(f"Reads a file using `{_short(call.func)}` {line}")
        elif name in ("os.getenv", "os.environ.get"):
            inputs.append(f"Reads an environment variable {line}")
        elif name.endswith(".parse_args"):
            inputs.append(f"Probably reads command-line arguments {line}")
        if name in RISKS:
            notes.append(f"`{name}` {RISKS[name]} {line}")
        elif name.startswith("subprocess."):
            notes.append(f"`{name}` may start another program {line}")
        elif name.startswith(NETWORK):
            notes.append(f"`{name}` may use the network {line}")

    for node in sorted((n for n in ast.walk(tree) if hasattr(n, "lineno")), key=lambda n: n.lineno):
        if isinstance(node, ast.Attribute) and full_name(node, aliases) == "sys.argv":
            inputs.append(f"Reads command-line arguments (line {node.lineno})")
        elif isinstance(node, ast.Raise):
            outputs.append(f"Can raise an error (line {node.lineno})")
        elif isinstance(node, ast.While) and isinstance(node.test, ast.Constant) and node.test.value:
            if not can_leave(node, aliases):
                notes.append(f"The loop on line {node.lineno} has no visible way to stop (possible infinite loop)")
        elif isinstance(node, ast.ExceptHandler):
            broad = node.type is None or full_name(node.type, aliases) in ("Exception", "BaseException")
            if broad and all(isinstance(s, ast.Pass) for s in node.body):
                notes.append(f"Line {node.lineno} silently ignores a very broad range of errors")

    return {"Overview": overview, "Inputs": inputs, "Outputs": outputs, "Important behaviour": notes}


def _short(node: ast.expr) -> str:
    try:
        text = ast.unparse(node)
    except ValueError:
        return "<value too large to show>"
    return text if len(text) <= 60 else text[:56] + "..."
