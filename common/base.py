"""Shared machinery used by every visitor."""

from __future__ import annotations

import ast


class BaseVisitor(ast.NodeVisitor):
    """Statement visitors add lines with ``say``; expression visitors return phrases."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.depth = 0

    def say(self, text: str, node: ast.AST | None = None) -> None:
        where = f" (line {node.lineno})" if node is not None else ""
        self.lines.append(f"{'    ' * self.depth}- {text}{where}")

    def block(self, statements: list[ast.stmt]) -> None:
        self.depth += 1
        for statement in statements:
            self.visit(statement)
        self.depth -= 1

    def describe(self, node: ast.AST) -> str:
        return self.visit(node)

    def operand(self, node: ast.AST) -> str:
        """Like ``describe``, but brackets compound expressions to keep grouping clear."""
        text = self.describe(node)
        compound = (ast.BinOp, ast.BoolOp, ast.Compare, ast.UnaryOp, ast.IfExp,
                    ast.Lambda, ast.NamedExpr)
        return f"({text})" if isinstance(node, compound) else text

    def join(self, nodes: list, empty: str = "nothing") -> str:
        parts = [self.operand(n) for n in nodes]
        if len(parts) < 2:
            return parts[0] if parts else empty
        return f"{', '.join(parts[:-1])} and {parts[-1]}"

    def generic_visit(self, node: ast.AST):
        """Fallback so that unsupported syntax is shown, never silently dropped."""
        if isinstance(node, ast.stmt):
            self.say(f"Runs this statement (no detailed explanation available): {code(node)}", node)
            return None
        return code(node)


def code(node: ast.AST) -> str:
    """Source form of a node, as inline code."""
    try:
        text = ast.unparse(node)
    except ValueError:  # e.g. integers too long to convert to text
        text = "<value too large to show>"
    return f"`{text}`"
