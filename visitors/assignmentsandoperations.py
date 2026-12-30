from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class AssignmentsAndOperationsVisitor(BaseVisitor):
    def _target(self, node: ast.expr) -> str:
        if isinstance(node, (ast.Tuple, ast.List)):
            names = ", ".join(self._target(e) for e in node.elts)
            return f"the names {names} (unpacked in order)"
        if isinstance(node, ast.Starred):
            return f"{self._target(node.value)} (which collects the leftover items)"
        return self.describe(node)

    def visit_Assign(self, node: ast.Assign):
        targets = " and also ".join(self._target(t) for t in node.targets)
        self.say(f"Sets {targets} to {self.describe(node.value)}", node)

    def visit_AugAssign(self, node: ast.AugAssign):
        symbol = self.visit(node.op)  # OperatorsVisitor returns the symbol
        self.say(f"Updates {self.describe(node.target)} using `{symbol}=` with "
                 f"{self.operand(node.value)} (mutable objects such as lists may be "
                 "changed in place)", node)

    def visit_AnnAssign(self, node: ast.AnnAssign):
        target, kind = self.describe(node.target), code(node.annotation)
        if node.value is None:
            self.say(f"Declares that {target} is meant to be of type {kind}, without giving it a value", node)
        else:
            self.say(f"Sets {target} (annotated as {kind}) to {self.describe(node.value)}", node)
