from __future__ import annotations

import ast

from common.base import BaseVisitor


class OtherStatementsVisitor(BaseVisitor):
    def visit_Assert(self, node: ast.Assert):
        message = f" with the message {self.describe(node.msg)}" if node.msg else ""
        self.say(f"Checks that {self.describe(node.test)}; if not, raises AssertionError{message} "
                 "(these checks are skipped when Python runs with -O)", node)

    def visit_Raise(self, node: ast.Raise):
        if node.exc is None:
            self.say("Re-raises the current error", node)
            return
        cause = f", recording {self.operand(node.cause)} as its cause" if node.cause else ""
        self.say(f"Raises an error: {self.describe(node.exc)}{cause}", node)

    def visit_Delete(self, node: ast.Delete):
        self.say(f"Deletes {self.join(node.targets)}", node)

    def visit_Global(self, node: ast.Global):
        self.say(f"States that {_names(node.names)} refers to the module-wide (global) variable", node)

    def visit_Nonlocal(self, node: ast.Nonlocal):
        self.say(f"States that {_names(node.names)} refers to a variable of an enclosing function", node)

    def visit_Pass(self, node: ast.Pass):
        self.say("Does nothing (`pass` is a placeholder)", node)

    def visit_Break(self, node: ast.Break):
        self.say("Leaves the nearest loop immediately", node)

    def visit_Continue(self, node: ast.Continue):
        self.say("Skips to the next round of the nearest loop", node)


def _names(names: list[str]) -> str:
    return ", ".join(f"`{n}`" for n in names)
