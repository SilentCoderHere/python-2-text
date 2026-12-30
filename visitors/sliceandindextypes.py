from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class SliceAndIndexTypesVisitor(BaseVisitor):
    # ast.Index and ast.ExtSlice are not produced since Python 3.9.
    def visit_Slice(self, node: ast.Slice) -> str:
        if node.step is not None:
            # With a step, the meaning of omitted bounds depends on its sign.
            start = code(node.lower) if node.lower else "the default start"
            stop = code(node.upper) if node.upper else "the default end"
            return f"from {start} to {stop} (end excluded), in steps of {code(node.step)}"
        start = f"position {code(node.lower)}" if node.lower else "the beginning"
        stop = f"up to but not including position {code(node.upper)}" if node.upper else "through the end"
        return f"from {start} {stop}"
