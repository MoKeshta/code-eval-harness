"""Evaluate candidate solutions (e.g. written by an AI model) against test suites.

Usage:
    python evaluate.py --candidates candidates/reference
    python evaluate.py --candidates candidates/flawed --verbose
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
MARKER = "__RESULT__"


def load_problems(problems_dir):
    problems = []
    for path in sorted(Path(problems_dir).glob("*.json")):
        with open(path, encoding="utf-8") as f:
            problem = json.load(f)
        problem["_path"] = str(path)
        problems.append(problem)
    return problems


def run_candidate(problem, candidate_file, timeout=5):
    """Run one candidate in a subprocess. Returns a list of per-test results."""
    names = [t["name"] for t in problem["tests"]]
    if not Path(candidate_file).exists():
        return [{"name": n, "passed": False, "error": "no candidate file"} for n in names]

    cmd = [sys.executable, "-I", str(HERE / "child_runner.py"),
           str(candidate_file), problem["function_name"], problem["_path"]]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return [{"name": n, "passed": False, "error": f"timeout after {timeout}s"} for n in names]

    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(MARKER):
            return json.loads(line[len(MARKER):])
    err = (proc.stderr.strip().splitlines() or ["no output"])[-1]
    return [{"name": n, "passed": False, "error": f"crashed: {err}"} for n in names]


def evaluate(problems_dir, candidates_dir, timeout=5):
    report = []
    for problem in load_problems(problems_dir):
        candidate_file = Path(candidates_dir) / f"{problem['id']}.py"
        results = run_candidate(problem, candidate_file, timeout)
        passed = sum(r["passed"] for r in results)
        report.append({"id": problem["id"], "title": problem["title"],
                       "passed": passed, "total": len(results), "results": results})
    return report


def print_report(report, verbose=False):
    total_pass = total = 0
    for item in report:
        status = "PASS" if item["passed"] == item["total"] else "FAIL"
        print(f"[{status}] {item['id']}: {item['passed']}/{item['total']} tests")
        if verbose or status == "FAIL":
            for r in item["results"]:
                if r["passed"]:
                    continue
                detail = r.get("error") or f"expected {r['expected']!r}, got {r['actual']!r}"
                print(f"        - {r['name']}: {detail}")
        total_pass += item["passed"]
        total += item["total"]
    pct = 100 * total_pass / total if total else 0
    print(f"\nOverall: {total_pass}/{total} tests passed ({pct:.0f}%)")
    return total_pass == total


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--problems", default=str(HERE / "problems"))
    parser.add_argument("--candidates", required=True,
                        help="folder with one <problem_id>.py per problem")
    parser.add_argument("--timeout", type=int, default=5)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--json", dest="json_out", help="also write the report to this file")
    args = parser.parse_args()

    report = evaluate(args.problems, args.candidates, args.timeout)
    ok = print_report(report, args.verbose)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
