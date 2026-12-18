"""Optional: ask an AI model to solve each problem, then evaluate it with evaluate.py.

Requires:  pip install anthropic   and   ANTHROPIC_API_KEY set in your environment.

Usage:
    python generate.py --model <model-name> --out candidates/my_model
    python evaluate.py --candidates candidates/my_model
"""
import argparse
import re
from pathlib import Path

from evaluate import HERE, load_problems

PROMPT = (
    "Solve the following problem in Python. Reply with ONLY one ```python code block "
    "containing the function, no explanation.\n\n"
    "Function name: {name}\n\nProblem: {prompt}"
)


def extract_code(text):
    match = re.search(r"```(?:python)?\n(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip() + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--problems", default=str(HERE / "problems"))
    args = parser.parse_args()

    try:
        import anthropic
    except ImportError:
        raise SystemExit("Install the SDK first: pip install anthropic")

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    for problem in load_problems(args.problems):
        reply = client.messages.create(
            model=args.model,
            max_tokens=1000,
            messages=[{"role": "user", "content": PROMPT.format(
                name=problem["function_name"], prompt=problem["prompt"])}],
        )
        text = "".join(block.text for block in reply.content if block.type == "text")
        (out_dir / f"{problem['id']}.py").write_text(extract_code(text), encoding="utf-8")
        print(f"wrote {out_dir / (problem['id'] + '.py')}")


if __name__ == "__main__":
    main()
