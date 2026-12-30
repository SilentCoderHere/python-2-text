from __future__ import annotations

import ast

from common.base import BaseVisitor
from common.operators import BINARY_WORDS, COMPARISON_WORDS, LOGICAL_OPERATORS


class BooleanAndComparisonOperationsVisitor(BaseVisitor):
    def visit_BoolOp(self, node: ast.BoolOp) -> str:
        word = LOGICAL_OPERATORS[type(node.op)]
        return f" {word} ".join(self.operand(v) for v in node.values)

    def visit_BinOp(self, node: ast.BinOp) -> str:
        return f"{self.operand(node.left)} {BINARY_WORDS[type(node.op)]} {self.operand(node.right)}"

    def visit_UnaryOp(self, node: ast.UnaryOp) -> str:
        value = self.operand(node.operand)
        if isinstance(node.op, ast.Not):
            return f"not {value}"
        if isinstance(node.op, ast.Invert):
            return f"the bitwise inverse of {value}"
        sign = "-" if isinstance(node.op, ast.USub) else "+"
        if isinstance(node.operand, ast.Constant):
            return f"`{sign}{node.operand.value!r}`"
        return f"{'the negative' if sign == '-' else 'unary plus'} of {value}"

    def visit_Compare(self, node: ast.Compare) -> str:
        parts, left = [], node.left
        for op, right in zip(node.ops, node.comparators):
            parts.append(f"{self.operand(left)} {COMPARISON_WORDS[type(op)]} {self.operand(right)}")
            left = right
        return " and also ".join(parts)
