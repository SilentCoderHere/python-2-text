from __future__ import annotations

import ast

from common.base import BaseVisitor


class ImportStatementsVisitor(BaseVisitor):
    """Explains imports from the source text alone.

    Modules are deliberately never imported: importing runs their code.
    """

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = "." * node.level + (node.module or "")
        for name in node.names:
            alias = f" as `{name.asname}`" if name.asname else ""
            if name.name == "*":
                self.say(f"Imports all public names from the `{module}` module", node)
            else:
                self.say(f"Imports `{name.name}` from the `{module}` module{alias}", node)

    def visit_Import(self, node: ast.Import) -> None:
        for name in node.names:
            alias = f" as `{name.asname}`" if name.asname else ""
            self.say(f"Imports the `{name.name}` module{alias}", node)
