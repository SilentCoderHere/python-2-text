from __future__ import annotations

import ast

from common.base import BaseVisitor


class ContextManagersVisitor(BaseVisitor):
    def _with(self, node, prefix: str) -> None:
        items = []
        for item in node.items:
            text = self.operand(item.context_expr)
            if item.optional_vars:
                text += f" (available as {self.operand(item.optional_vars)})"
            items.append(text)
        self.say(f"{prefix} {' and '.join(items)}, and runs the following; its cleanup "
                 "step runs afterwards, even if an error occurs", node)
        self.block(node.body)

    def visit_With(self, node: ast.With):
        self._with(node, "Uses")

    def visit_AsyncWith(self, node: ast.AsyncWith):
        self._with(node, "Asynchronously uses")
