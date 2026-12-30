from __future__ import annotations

import ast

from common.base import BaseVisitor


class DataStructuresVisitor(BaseVisitor):
    def _collection(self, kind: str, elements: list) -> str:
        if not elements:
            return f"an empty {kind}"
        if len(elements) > 8:
            return f"a {kind} of {len(elements)} items starting with {self.join(elements[:3])}"
        return f"a {kind} containing {self.join(elements)}"

    def visit_List(self, node: ast.List) -> str:
        return self._collection("list", node.elts)

    def visit_Tuple(self, node: ast.Tuple) -> str:
        return self._collection("tuple", node.elts)

    def visit_Set(self, node: ast.Set) -> str:
        return self._collection("set", node.elts)

    def visit_Dict(self, node: ast.Dict) -> str:
        if not node.keys:
            return "an empty dictionary"
        entries = [
            f"all entries of {self.operand(v)}" if k is None
            else f"{self.operand(k)} mapped to {self.operand(v)}"
            for k, v in zip(node.keys, node.values)
        ]
        if len(entries) > 8:
            entries = entries[:3] + [f"{len(entries) - 3} more entries"]
        return "a dictionary with " + ", ".join(entries)
