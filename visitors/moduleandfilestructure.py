from __future__ import annotations

import ast

from common.base import BaseVisitor


class ModuleAndFileStructureVisitor(BaseVisitor):
    def visit_Module(self, node: ast.Module):
        """Entry point: explains each top-level statement in order."""
        body = node.body
        if ast.get_docstring(node) is not None:
            self.say(f"The file's own description says: {first_line(ast.get_docstring(node))}")
            body = body[1:]
        for statement in body:
            self.visit(statement)

    def visit_Interactive(self, node: ast.Interactive):
        for statement in node.body:
            self.visit(statement)

    def visit_Expression(self, node: ast.Expression):
        self.say(f"Works out {self.describe(node.body)}")


def first_line(docstring: str) -> str:
    """First line of a docstring, with control characters removed."""
    line = (docstring.strip().splitlines() or [""])[0]
    return '"' + "".join(c for c in line if c.isprintable()) + '"'
