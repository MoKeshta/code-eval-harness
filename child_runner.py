"""Runs inside a separate process: loads one candidate file and executes its tests.

Isolating each candidate in its own subprocess means a crash, infinite loop,
or stray print() in model-written code cannot break the evaluator itself.
"""
import copy
import importlib.util
import json
import sys

MARKER = "__RESULT__"


def main():
    candidate_path, function_name, problem_path = sys.argv[1:4]
    with open(problem_path, encoding="utf-8") as f:
        problem = json.load(f)

    results = []
    try:
        spec = importlib.util.spec_from_file_location("candidate", candidate_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        func = getattr(module, function_name)
    except Exception as exc:  # import error, syntax error, missing function
        for t in problem["tests"]:
            results.append({"name": t["name"], "passed": False,
                            "error": f"load failed: {type(exc).__name__}: {exc}"})
        print(MARKER + json.dumps(results))
        return

    for t in problem["tests"]:
        args = copy.deepcopy(t["args"])
        try:
            actual = func(*args)
            actual = json.loads(json.dumps(actual))  # tuples -> lists, etc.
            passed = actual == t["expected"]
            entry = {"name": t["name"], "passed": passed}
            if not passed:
                entry["expected"] = t["expected"]
                entry["actual"] = actual
        except Exception as exc:
            entry = {"name": t["name"], "passed": False,
                     "error": f"{type(exc).__name__}: {exc}"}
        results.append(entry)

    print(MARKER + json.dumps(results))


if __name__ == "__main__":
    main()
