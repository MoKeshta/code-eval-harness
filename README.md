# Code Eval Harness

A small, dependency-free Python tool for **evaluating code written by AI models** (or people)
against edge-case test suites. It's built around the question: *"Does this solution actually
hold up, or does it only look right?"*

Each candidate runs in its own subprocess with a timeout, so infinite loops, crashes, syntax
errors, and stray `print()` calls in generated code can't break the evaluator.

## Why I built it

Models often write code that passes the obvious cases and fails on subtle ones: touching
intervals, duplicate values, leading zeros, unicode digits. This project turns those weak
spots into repeatable tests, and shows the difference between a correct and a flawed solution.

## Project layout

| Path | Purpose |
|---|---|
| `problems/*.json` | Problem statement + test cases (including tricky edge cases) |
| `candidates/reference/` | Correct solutions (should score 100%) |
| `candidates/flawed/` | Solutions with realistic, subtle bugs (should be caught) |
| `evaluate.py` | Runs candidates and prints a pass/fail report |
| `child_runner.py` | Sandboxed subprocess that executes one candidate |
| `generate.py` | *Optional:* asks an AI model to solve the problems |
| `tests/` | Unit tests for the harness itself |

## Usage

Requires Python 3.8+. No installs needed.

```bash
python evaluate.py --candidates candidates/reference
python evaluate.py --candidates candidates/flawed
python evaluate.py --candidates candidates/flawed --json report.json
python -m unittest discover -s tests -v
```

Example output on the flawed solutions:

```
[FAIL] merge_intervals: 6/7 tests
        - touching: expected [[1, 5]], got [[1, 3], [3, 5]]
[FAIL] second_largest: 4/7 tests
        - all_equal: expected None, got 7
```

### Evaluate a real model (optional)

```bash
pip install anthropic
export ANTHROPIC_API_KEY=...        # Windows PowerShell: $env:ANTHROPIC_API_KEY="..."
python generate.py --model <model-name> --out candidates/my_model
python evaluate.py --candidates candidates/my_model --verbose
```

## Adding a problem

1. Create `problems/<id>.json` with `id`, `title`, `function_name`, `prompt`, and `tests`
   (each test has `name`, `args` as a list, and `expected`).
2. Add `candidates/reference/<id>.py` with a correct solution.
3. Add a subtly wrong one in `candidates/flawed/<id>.py` to confirm your tests catch it.

## Limitations

The subprocess isolation guards against crashes and hangs, but it is **not a security
sandbox**. Don't run untrusted code with it on a machine you care about.
