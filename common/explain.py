"""Turns Python source text into a plain-English report. Never runs the code."""

from __future__ import annotations

import ast
import platform
import warnings

from common.summary import summarise
from visitors import Explainer

MAX_CHARS = 200_000


class ExplainError(Exception):
    """The input cannot be explained; the message is meant for the user."""


def parse(source: str) -> ast.Module:
    if not source.strip():
        raise ExplainError("No code was provided.")
    if len(source) > MAX_CHARS:
        raise ExplainError(f"The input is too large (limit: {MAX_CHARS:,} characters). "
                           "Try explaining a smaller part.")
    if "\0" in source:
        raise ExplainError("The input contains null bytes, so it is not Python source text.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(source)
            # Catches errors ast.parse allows, such as `return` outside a function.
            # Compiling does not execute anything.
            compile(source, "<input>", "exec", dont_inherit=True)
    except SyntaxError as error:
        raise ExplainError(_syntax_message(source, error)) from None
    except (RecursionError, MemoryError):
        raise ExplainError("The code is nested too deeply to analyse.") from None
    except ValueError as error:
        raise ExplainError(f"The code could not be read: {error}") from None
    return tree


def _syntax_message(source: str, error: SyntaxError) -> str:
    lines = source.split("\n")
    number = error.lineno or len(lines)
    parts = [f"This is not valid Python {platform.python_version()} code.",
             f"{type(error).__name__} on line {number}: {error.msg}"]
    if 0 < number <= len(lines) and lines[number - 1].strip():
        text = lines[number - 1].rstrip().expandtabs(1)
        parts.append(f"    {text}")
        if error.offset and error.offset > 0:
            parts.append("    " + " " * min(error.offset - 1, len(text)) + "^")
    hints = ("was never closed", "unterminated", "unexpected EOF", "expected an indented block")
    if any(h in error.msg for h in hints):
        parts.append("The code looks incomplete. Check for a missing bracket, quote or indented block.")
    return "\n".join(parts)


def explain(source: str) -> str:
    """Return the full report for ``source`` or raise ``ExplainError``."""
    tree = parse(source)
    if not tree.body:
        raise ExplainError("There are no statements to explain (only comments or blank lines).")
    try:
        explainer = Explainer()
        explainer.visit(tree)
        summary = summarise(tree)
    except RecursionError:
        raise ExplainError("The code is nested too deeply to explain.") from None

    report = []
    for title, items in summary.items():
        report.append(title.upper())
        unique = list(dict.fromkeys(items))
        report += [f"- {item}" for item in unique] or ["- Nothing detected"]
        report.append("")
    report += ["STEP BY STEP", *explainer.lines]
    return "\n".join(report)
