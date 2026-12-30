import contextlib
import io
import os
import sys
import tempfile
import unittest

from common.explain import MAX_CHARS, ExplainError, explain
from main import main


def steps(source):
    return explain(source).split("STEP BY STEP\n")[1]


def section(source, title):
    return explain(source).split(title + "\n")[1].split("\n\n")[0]


class WordingTests(unittest.TestCase):
    def assert_steps(self, source, *fragments):
        text = steps(source)
        for fragment in fragments:
            self.assertIn(fragment, text)

    def test_original_sample(self):
        self.assert_steps("global x, y\nx = 1\n", "`x`, `y` refers to the module-wide", "Sets `x` to `1`")

    def test_grouping_is_kept(self):
        self.assert_steps("y = (a + b) * c", "(`a` plus `b`) times `c`")

    def test_nested_calls_are_bracketed(self):
        self.assert_steps("m = sum(a) / len(b)", "the result of `sum(a)` divided by the result of `len(b)`")
        self.assert_steps("m = f(x + 1) * 2", "(the result of calling `f` with (`x` plus `1`)) times `2`")

    def test_chained_comparison(self):
        self.assert_steps("ok = 0 < x <= 9", "`0` is less than `x` and also `x` is at most `9`")

    def test_invert_and_augmented(self):
        self.assert_steps("y = ~x\ny @= m", "bitwise inverse of `x`", "`@=`")

    def test_slices(self):
        self.assert_steps("a = s[1:3]", "from position `1` up to but not including position `3`")
        self.assert_steps("a = s[::-1]", "in steps of `-1`")

    def test_elif_and_loop_else(self):
        self.assert_steps("if a:\n pass\nelif b:\n pass\nelse:\n pass", "Otherwise, if `b`", "Otherwise:")
        self.assert_steps("for i in x:\n break\nelse:\n pass", "finishes without `break`")

    def test_parameters(self):
        self.assert_steps("def f(a, /, b=2, *c, d, **e): pass",
                          "`a` (by position only)", "`b` (defaults to `2`)", "`d` (by name only)",
                          "`e` (collects any extra named values)")

    def test_relative_and_unknown_imports(self):
        self.assert_steps("from . import a\nfrom no_such_pkg import b as c",
                          "from the `.` module", "Imports `b` from the `no_such_pkg` module as `c`")

    def test_broad_syntax_has_no_fallbacks(self):
        source = '''
import asyncio
@dec
class A(B, metaclass=M):
    x: int = 0
    async def f(self):
        async with a() as b, c():
            async for i in d:
                await e(i)
        return [i for i in f if i], {i for i in f}, {i: 1 for i in f}, (i for i in f)
def g():
    x = yield 1
    yield from h(*x, **y)
    def inner():
        nonlocal x
        del x
while (n := read()) and not done:
    try:
        assert n, "bad"
    except (OSError, KeyError) as err:
        raise RuntimeError() from err
    else:
        continue
    finally:
        ...
z = lambda q: q if q else {**q, "k": f"{q!r:>4}"}
'''
        self.assertNotIn("no detailed explanation", explain(source))


    @unittest.skipIf(sys.version_info < (3, 10), "match needs Python 3.10+")
    def test_match(self):
        self.assert_steps("match p:\n case (0, y) if y > 0:\n  pass\n case _:\n  pass",
                          "matches the pattern `[0, y]`", "In any other case")

    @unittest.skipIf(sys.version_info < (3, 12), "needs Python 3.12+")
    def test_newer_syntax(self):
        self.assert_steps("type N = int\ntry:\n pass\nexcept* OSError:\n pass",
                          "type alias `N`", "`except*`")


class SummaryTests(unittest.TestCase):
    def test_inputs_and_outputs(self):
        with open(os.path.join("examples", "grades.py"), encoding="utf-8") as f:
            source = f.read()
        self.assertIn("Asks the user", section(source, "INPUTS"))
        outputs = section(source, "OUTPUTS")
        for fragment in ("for writing", "report.write", "Prints", "can return", "raise"):
            self.assertIn(fragment, outputs)

    def test_aliased_risky_call(self):
        self.assertIn("deletes a file", section("from os import remove as rm\nrm('x')", "IMPORTANT BEHAVIOUR"))

    def test_infinite_loop_detection(self):
        for source, expected in [("while True:\n pass", True),
                                 ("while True:\n for i in x:\n  break", True),
                                 ("while True:\n break", False)]:
            self.assertEqual("infinite" in explain(source), expected, source)

    def test_mutable_default(self):
        self.assertIn("shared between calls", explain("def f(a=[]): pass"))


class SafetyAndErrorTests(unittest.TestCase):
    def test_code_and_imports_are_never_run(self):
        with tempfile.TemporaryDirectory() as folder:
            marker = os.path.join(folder, "ran")
            with open(os.path.join(folder, "evil_mod.py"), "w") as f:
                f.write(f"open({marker!r}, 'w')\nx = 1\n")
            sys.path.insert(0, folder)
            try:
                explain(f"from evil_mod import x\nopen({marker!r}, 'w')")
            finally:
                sys.path.remove(folder)
            self.assertFalse(os.path.exists(marker))

    def test_bad_input(self):
        cases = {"": "No code", "# hi": "no statements", "def f(:": "SyntaxError on line 1",
                 "x = (1,": "incomplete", "if x:\n": "incomplete", "return 1": "outside function",
                 "break": "outside loop", "a\0b": "null bytes", "x" * (MAX_CHARS + 1): "too large",
                 "x=" + "+".join("1" * 90000): "too deeply"}
        for source, expected in cases.items():
            with self.subTest(source=source[:20]):
                with self.assertRaisesRegex(ExplainError, expected):
                    explain(source)

    def test_huge_integer_does_not_crash(self):
        self.assertIn("Sets `x`", explain("x = 0x" + "f" * 5000))

    def test_limitations_are_stated(self):
        self.assertIn("not guaranteed", explain("x = 1"))


class CliTests(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = main(list(argv))
        return status, out.getvalue(), err.getvalue()

    def test_snippet_and_file(self):
        self.assertEqual(self.run_cli("-c", "x = 1")[0], 0)
        self.assertIn("average", self.run_cli(os.path.join("examples", "grades.py"))[1])

    def test_errors_go_to_stderr(self):
        for argv in (["missing.py"], ["."], ["-c", "def"]):
            status, out, err = self.run_cli(*argv)
            self.assertEqual((status, out), (1, ""))
            self.assertTrue(err.startswith("Error:"))


if __name__ == "__main__":
    unittest.main()
