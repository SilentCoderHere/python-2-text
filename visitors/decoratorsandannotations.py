from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class DecoratorsAndAnnotationsVisitor(BaseVisitor):
    # Parameters and decorators are explained alongside their function or class.
    def visit_NamedExpr(self, node: ast.NamedExpr) -> str:
        return f"{self.operand(node.value)}, also saving it as {self.operand(node.target)}"

    def visit_TypeAlias(self, node):  # Python 3.12+
        self.say(f"Defines the type alias {code(node.name)} to mean {code(node.value)}", node)

    def decorators(self, node) -> None:
        for decorator in reversed(node.decorator_list):
            self.say(f"Applies the decorator {code(decorator)} to `{node.name}`, "
                     "which may change how it behaves", decorator)
