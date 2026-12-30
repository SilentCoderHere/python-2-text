"""Command-line interface: explain Python code in plain English."""

from __future__ import annotations

import argparse
import os
import sys
from importlib.util import decode_source

from common.explain import MAX_CHARS, ExplainError, explain


def read_source(args: argparse.Namespace) -> str:
    if args.code is not None:
        return args.code
    if args.file and args.file != "-":
        try:
            with open(args.file, "rb") as f:
                data = f.read(MAX_CHARS * 4 + 1)
        except OSError as error:
            raise ExplainError(f"Cannot read '{args.file}': {error.strerror}") from None
    else:
        if sys.stdin.isatty():
            end = "Ctrl-Z then Enter" if sys.platform == "win32" else "Ctrl-D"
            print(f"Paste your Python code, then press {end} on a new line:", file=sys.stderr)
        data = sys.stdin.buffer.read(MAX_CHARS * 4 + 1)
    try:
        return decode_source(data)  # honours BOMs and encoding comments
    except (UnicodeError, SyntaxError, LookupError):
        raise ExplainError("Cannot decode the input. Is it a UTF-8 Python source file?") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python-to-text",
        description="Explain Python code in plain English without running it.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("file", nargs="?", help="Python file to explain ('-' for standard input)")
    group.add_argument("-c", "--code", help="a snippet of code to explain")
    args = parser.parse_args(argv)

    # Some consoles cannot print every character found in source code.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")

    try:
        print(explain(read_source(args)))
    except ExplainError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except BrokenPipeError:  # output was piped to something like `head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
