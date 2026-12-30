from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class AttributesAndSubscriptsVisitor(BaseVisitor):
    def visit_Attribute(self, node: ast.Attribute) -> str:
        if _is_dotted_name(node):
            return code(node)
        return f"the `{node.attr}` attribute of {self.operand(node.value)}"

    def visit_Subscript(self, node: ast.Subscript) -> str:
        target = self.operand(node.value)
        if isinstance(node.slice, ast.Slice):
            return f"the slice of {target} {self.describe(node.slice)}"
        return f"the item at {self.operand(node.slice)} in {target}"


def _is_dotted_name(node: ast.AST) -> bool:
    while isinstance(node, ast.Attribute):
        node = node.value
    return isinstance(node, ast.Name)
