from __future__ import annotations

import ast

from common.base import BaseVisitor


class ComprehensionsVisitor(BaseVisitor):
    def _loops(self, generators: list) -> str:
        parts = []
        for gen in generators:
            text = f"for each {self.operand(gen.target)} in {self.operand(gen.iter)}"
            if gen.is_async:
                text = "asynchronously " + text
            if gen.ifs:
                text += " where " + " and ".join(self.operand(i) for i in gen.ifs)
            parts.append(text)
        return ", then ".join(parts)

    def visit_ListComp(self, node: ast.ListComp) -> str:
        return f"a new list of {self.operand(node.elt)} {self._loops(node.generators)}"

    def visit_SetComp(self, node: ast.SetComp) -> str:
        return f"a new set of {self.operand(node.elt)} {self._loops(node.generators)}"

    def visit_DictComp(self, node: ast.DictComp) -> str:
        return (f"a new dictionary mapping {self.operand(node.key)} to "
                f"{self.operand(node.value)} {self._loops(node.generators)}")

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> str:
        return (f"a lazy sequence (produced only as needed) of {self.operand(node.elt)} "
                f"{self._loops(node.generators)}")
