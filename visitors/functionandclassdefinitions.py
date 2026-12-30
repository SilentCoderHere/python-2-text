from __future__ import annotations

import ast

from common.base import BaseVisitor, code
from visitors.moduleandfilestructure import first_line


class FunctionAndClassDefinitionsVisitor(BaseVisitor):
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._function(node, "function")

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._function(node, "asynchronous function (it runs only when awaited or scheduled)")

    def _function(self, node, kind: str) -> None:
        params = parameters(node.args)
        takes = "; ".join(params) if params else "no inputs"
        returns = f" Its declared return type is {code(node.returns)}." if node.returns else ""
        self.say(f"Defines the {kind} `{node.name}`, which takes: {takes}.{returns} "
                 "Its body runs only when it is called", node)
        self.decorators(node)
        self._body(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        bases = [code(b) for b in node.bases]
        parent = f", based on {', '.join(bases)}" if bases else ""
        options = "".join(f", with {code(k)}" for k in node.keywords)
        self.say(f"Defines the class `{node.name}`{parent}{options} (a blueprint for objects)", node)
        self.decorators(node)
        self._body(node)

    def _body(self, node) -> None:
        body = node.body
        docstring = ast.get_docstring(node)
        if docstring is not None:
            self.depth += 1
            self.say(f"Its own description says: {first_line(docstring)}")
            self.depth -= 1
            body = body[1:]
        self.block(body)


def parameters(args: ast.arguments) -> list[str]:
    """One plain-English description per parameter."""
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + args.defaults
    entries = []
    for index, (arg, default) in enumerate(zip(positional, defaults)):
        note = "by position only" if index < len(args.posonlyargs) else ""
        entries.append((arg, default, note))
    if args.vararg:
        entries.append((args.vararg, None, "collects any extra positional values"))
    entries += [(a, d, "by name only") for a, d in zip(args.kwonlyargs, args.kw_defaults)]
    if args.kwarg:
        entries.append((args.kwarg, None, "collects any extra named values"))

    result = []
    for arg, default, note in entries:
        details = []
        if arg.annotation:
            details.append(f"annotated {code(arg.annotation)}")
        if default is not None:
            details.append(f"defaults to {code(default)}")
        if note:
            details.append(note)
        result.append(f"`{arg.arg}`" + (f" ({', '.join(details)})" if details else ""))
    return result
