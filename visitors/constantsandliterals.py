from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class ConstantsAndLiteralsVisitor(BaseVisitor):
    def visit_Constant(self, node: ast.Constant) -> str:
        if node.value is Ellipsis:
            return "the placeholder `...`"
        if isinstance(node.value, str):
            text = repr(node.value)
            return f"the text {text if len(text) <= 60 else text[:56] + '...'}"
        return code(node)

    def visit_Name(self, node: ast.Name) -> str:
        return f"`{node.id}`"
