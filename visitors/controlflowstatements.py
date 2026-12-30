from __future__ import annotations

import ast

from common.base import BaseVisitor, code


class ControlFlowStatementsVisitor(BaseVisitor):
    def visit_If(self, node: ast.If):
        if _is_main_guard(node.test):
            self.say("Only when this file is run directly (not imported):", node)
        else:
            self.say(f"If {self.describe(node.test)}:", node)
        self.block(node.body)
        rest = node.orelse
        while len(rest) == 1 and isinstance(rest[0], ast.If):  # elif chain
            self.say(f"Otherwise, if {self.describe(rest[0].test)}:", rest[0])
            self.block(rest[0].body)
            rest = rest[0].orelse
        if rest:
            self.say("Otherwise:")
            self.block(rest)

    def _loop_else(self, node) -> None:
        if node.orelse:
            self.say("If the loop finishes without `break`:")
            self.block(node.orelse)

    def visit_While(self, node: ast.While):
        if isinstance(node.test, ast.Constant) and node.test.value:
            self.say("Repeats the following indefinitely, until something inside stops it:", node)
        else:
            self.say(f"Repeats the following as long as {self.describe(node.test)}:", node)
        self.block(node.body)
        self._loop_else(node)

    def _for(self, node, prefix: str) -> None:
        self.say(f"{prefix} {self.operand(node.target)} in {self.operand(node.iter)}:", node)
        self.block(node.body)
        self._loop_else(node)

    def visit_For(self, node: ast.For):
        self._for(node, "For each")

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self._for(node, "Asynchronously, for each")

    def visit_Try(self, node: ast.Try):
        self.say("Tries to run the following:", node)
        self.block(node.body)
        for handler in node.handlers:
            self.visit(handler)
        if node.orelse:
            self.say("If no error occurred:")
            self.block(node.orelse)
        if node.finalbody:
            self.say("In every case, before moving on:")
            self.block(node.finalbody)

    def visit_TryStar(self, node):  # Python 3.11+ (except*)
        self.say("Note: the handlers below use `except*`, so several may run, each for "
                 "matching errors within an exception group", node)
        self.visit_Try(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        kind = code(node.type) if node.type else "any kind"
        saved = f" (saved as `{node.name}`)" if node.name else ""
        self.say(f"If an error of {kind} occurs{saved}:", node)
        self.block(node.body)

    def visit_Match(self, node: ast.Match):
        self.say(f"Compares {self.describe(node.subject)} against these patterns, running "
                 "only the first that matches:", node)
        self.depth += 1
        for case in node.cases:
            pattern = case.pattern
            if isinstance(pattern, ast.MatchAs) and pattern.pattern is None:
                text = "In any other case" + (f" (saved as `{pattern.name}`)" if pattern.name else "")
            else:
                text = f"If it matches the pattern {code(pattern)}"
            if case.guard:
                text += f" and {self.describe(case.guard)}"
            self.say(text + ":", pattern)
            self.block(case.body)
        self.depth -= 1


def _is_main_guard(test: ast.expr) -> bool:
    return ast.unparse(test) in ("__name__ == '__main__'", "'__main__' == __name__")
