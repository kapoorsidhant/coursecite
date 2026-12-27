import json
import sys
from pathlib import Path

from fastapi import HTTPException

from app.ask import AskRequest, ask
from app.documents import split_paragraphs
from app.store import PARAGRAPHS

EVALS_FOLDER = Path(__file__).parent
CASES = json.loads((EVALS_FOLDER / "cases.json").read_text(encoding="utf-8"))


def run_case(case: dict) -> tuple[bool, str]:
    """Load the case's document, ask the question, and check the result."""
    text = (EVALS_FOLDER / "docs" / case["doc"]).read_text(encoding="utf-8")
    PARAGRAPHS.clear()
    PARAGRAPHS.update(split_paragraphs(text))

    try:
        result = ask(AskRequest(question=case["question"]))
    except HTTPException as error:
        return False, f"error {error.status_code}: {error.detail}"

    if case["expect"] == "refuse":
        passed = not result.answered
        detail = "refused" if passed else f"answered: {result.answer[:60]}"
    else:
        cited_right_paragraph = any(n in case["paragraphs"] for n in result.cited_paragraphs)
        passed = result.answered and cited_right_paragraph
        detail = f"cited {result.cited_paragraphs}, expected {case['paragraphs']}" if result.answered else "refused"
    return passed, detail


def main() -> None:
    passed_count = 0
    for case in CASES:
        passed, detail = run_case(case)
        passed_count += passed
        print(f"{'PASS' if passed else 'FAIL'}  [{case['doc']}] {case['question']}  ({detail})")

    print(f"\n{passed_count}/{len(CASES)} passed ({passed_count / len(CASES):.0%})")


if __name__ == "__main__":
    passed_count = main()
    if passed_count < len(CASES):
        sys.exit(1)  # tells GitHub Actions the check failed