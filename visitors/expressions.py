from __future__ import annotations

import ast

from common.base import BaseVisitor


class ExpressionsVisitor(BaseVisitor):
    def visit_Expr(self, node: ast.Expr):
        value = node.value
        if isinstance(value, ast.Call):
            self.say(f"Calls {self.call_phrase(value)}", node)
        elif isinstance(value, ast.Await) and isinstance(value.value, ast.Call):
            self.say(f"Calls {self.call_phrase(value.value)} and waits for it to finish", node)
        elif isinstance(value, ast.Constant) and value.value is Ellipsis:
            self.say("Does nothing here (`...` is a placeholder)", node)
        elif isinstance(value, ast.Constant):
            self.say("Contains a standalone value that has no effect (often a comment-like string)", node)
        elif isinstance(value, (ast.Yield, ast.YieldFrom)):
            text = self.describe(value)
            self.say(text[0].upper() + text[1:], node)
        else:
            self.say(f"Evaluates {self.describe(value)} and discards the result", node)

    def visit_Return(self, node: ast.Return):
        if node.value is None:
            self.say("Stops the function and returns `None`", node)
        else:
            self.say(f"Returns {self.describe(node.value)}", node)

    def visit_Yield(self, node: ast.Yield) -> str:
        value = self.operand(node.value) if node.value else "`None`"
        return f"hands {value} to the caller and pauses until asked to continue"

    def visit_YieldFrom(self, node: ast.YieldFrom) -> str:
        return f"hands the caller every value from {self.operand(node.value)}, one at a time"

    def visit_Await(self, node: ast.Await) -> str:
        return f"the awaited result of {self.operand(node.value)}"
