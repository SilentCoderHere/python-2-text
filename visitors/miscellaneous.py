from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class MiscellaneousVisitor(BaseVisitor):
    def visit_JoinedStr(self, node: ast.JoinedStr) -> str:
        inserted = [self.describe(v) for v in node.values if isinstance(v, ast.FormattedValue)]
        if not inserted:
            return f"the text {code(node)}"
        return f"the formatted text {code(node)} (filling in {', '.join(inserted)})"

    def visit_FormattedValue(self, node: ast.FormattedValue) -> str:
        return self.operand(node.value)

    def visit_Starred(self, node: ast.Starred) -> str:
        return f"the unpacked items of {self.operand(node.value)}"

    def visit_IfExp(self, node: ast.IfExp) -> str:
        return (f"{self.operand(node.body)} if {self.operand(node.test)}, "
                f"otherwise {self.operand(node.orelse)}")
