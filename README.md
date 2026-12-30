# Python to Plain English

Explains Python code in readable English: an overview, likely inputs and outputs,
behaviour worth knowing about, and a step-by-step walkthrough with line numbers.
The code is analysed, never run.

## Requirements

Python 3.9 or newer. No third-party packages are needed to run or test it.
Code is parsed by the Python you run the tool with, so newer syntax needs a newer Python.

## Run

From this folder (use `py` instead of `python` on Windows if needed):

    python main.py examples/grades.py      # explain a file
    python main.py -c "x = [n*n for n in range(5)]"
    python main.py                         # paste code, then Ctrl-D (Windows: Ctrl-Z, Enter)
    cat script.py | python main.py -       # read from a pipe

The exit status is 0 on success and 1 if the input could not be explained.

## Test

    python -m unittest discover -s tests -t .

## Layout

- `main.py`: command line
- `common/explain.py`: input checks, error messages, report assembly
- `common/summary.py`: inputs, outputs and behaviour heuristics
- `common/base.py`, `common/operators.py`: shared helpers and wording
- `visitors/`: one visitor per category of Python syntax

## Limitations

- **Explanations are not guaranteed to be correct or complete.**
- It is rule-based: it describes what the code says, not why, or whether it works.
- Types and values are unknown, so `a + b` is described as "plus" even for text or lists.
- Inputs, outputs and warnings are guesses based on names. A redefined `print`, or a
  file or network access hidden inside another function or library, will mislead it.
  It is not a security scanner.
- Only one file at a time; imports are not followed.
- Comments are ignored, and only the first line of a docstring is shown.
- Some expressions (match patterns, type annotations) are shown as code, and very
  long expressions can read awkwardly. Long literals are shortened.
- Input is limited to 200,000 characters. Explanations are in English only.
