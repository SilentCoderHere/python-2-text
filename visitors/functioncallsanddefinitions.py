from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class FunctionCallsAndDefinitionsVisitor(BaseVisitor):
    def call_phrase(self, node: ast.Call) -> str:
        args = [self.operand(a) for a in node.args]
        args += [
            f"`{k.arg}` set to {self.operand(k.value)}" if k.arg
            else f"named arguments unpacked from {self.operand(k.value)}"
            for k in node.keywords
        ]
        target = self.operand(node.func)
        return f"{target} with {', '.join(args)}" if args else f"{target} with no arguments"

    def visit_Call(self, node: ast.Call) -> str:
        values = node.args + [k.value for k in node.keywords]
        simple = (ast.Name, ast.Constant, ast.Attribute)
        if all(isinstance(v, simple) for v in values) and isinstance(node.func, simple):
            short = code(node)
            if len(short) <= 50:
                return f"the result of {short}"
        return f"(the result of calling {self.call_phrase(node)})"

    def visit_Lambda(self, node: ast.Lambda) -> str:
        params = ast.unparse(node.args)
        takes = f"takes `{params}` and " if params else ""
        return f"a small unnamed function that {takes}returns {self.operand(node.body)}"
