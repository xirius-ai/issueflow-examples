"""Decide whether a design note needs a person, from answers to a few questions.

Rule: every answer is "no" -> CONTINUE. Anything else -> NEEDS_YOU. That
includes "yes", a missing answer and an unclear answer: when in doubt, a person
looks.

The questions, the notes and the answers are plain files next to this script.
Edit them and run again; no code changes.

Run:  python review_gate.py [--note NAME]
"""

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

CONTINUE = "CONTINUE"
NEEDS_YOU = "NEEDS_YOU"

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Trigger:
    """One question that brought the note to a person."""

    question_id: str
    question: str
    problem: str  # "answered yes", "answer missing" or "answer unclear"
    reason: str = ""


@dataclass
class Decision:
    verdict: str
    triggers: list[Trigger] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    # (question_id, question, answer shown, reason), in question order.
    lines: list[tuple[str, str, str, str]] = field(default_factory=list)


def load_questions(path: Path) -> list[dict]:
    """Read the question list. Raises ValueError if it cannot be used."""
    try:
        questions = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read questions from {path.name}: {error}") from error
    if not isinstance(questions, list) or not questions:
        raise ValueError(f"{path.name} must be a non-empty list of questions")
    seen = set()
    for item in questions:
        if not isinstance(item, dict) or not item.get("id") or not item.get("question"):
            raise ValueError(f'{path.name}: each entry needs an "id" and a "question"')
        if item["id"] in seen:
            raise ValueError(f'{path.name}: the id "{item["id"]}" appears twice')
        seen.add(item["id"])
    return questions


def load_answers(path: Path) -> tuple[dict, list[str]]:
    """Read one note's answers. A file that cannot be used gives no answers.

    Returns (answers, warnings). With no answers every question counts as
    missing, so the note stops.
    """
    if not path.is_file():
        return {}, [f"no answers file {path.name}"]
    try:
        answers = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return {}, [f"cannot read {path.name}: {error}"]
    if not isinstance(answers, dict):
        return {}, [f"{path.name} must hold an object of answers"]
    return answers, []


def decide(questions: list[dict], answers: dict) -> Decision:
    """Apply the rule to one note's answers."""
    decision = Decision(verdict=CONTINUE)
    known = {q["id"] for q in questions}

    for extra in sorted(set(answers) - known):
        decision.warnings.append(f'ignored an answer for unknown question "{extra}"')

    for q in questions:
        answer, reason = _read_entry(answers.get(q["id"]))
        if answer == "no":
            problem = ""
        elif answer == "yes":
            problem = "answered yes"
        elif answer == "":
            problem = "answer missing"
        else:
            problem = "answer unclear"

        shown = answer if answer in ("yes", "no") else problem
        decision.lines.append((q["id"], q["question"], shown, reason))
        if problem:
            decision.verdict = NEEDS_YOU
            decision.triggers.append(Trigger(q["id"], q["question"], problem, reason))
    return decision


def _read_entry(entry) -> tuple[str, str]:
    """Return (normalised answer, reason). The answer is "" when there is none."""
    if entry is None:
        return "", ""
    if not isinstance(entry, dict):
        return "?", ""
    reason = entry.get("reason")
    reason = reason.strip() if isinstance(reason, str) else ""
    raw = entry.get("answer")
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return "", reason
    if not isinstance(raw, str):
        return "?", reason
    return raw.strip().lower(), reason


def note_names(notes_dir: Path) -> list[str]:
    return sorted(p.stem for p in notes_dir.glob("*.md"))


def check_note(name: str, questions: list[dict], answers_dir: Path) -> Decision:
    answers, warnings = load_answers(answers_dir / f"{name}.json")
    decision = decide(questions, answers)
    decision.warnings = warnings + decision.warnings
    return decision


def format_decision(name: str, decision: Decision) -> str:
    title = "continues" if decision.verdict == CONTINUE else "needs you"
    out = [f"{name}: {title}"]
    triggered = {t.question_id for t in decision.triggers}
    for qid, question, answer, reason in decision.lines:
        mark = "  <-- needs you" if qid in triggered else ""
        text = f"  {qid}: {question} {answer}"
        out.append(text + (f" ({reason})" if reason else "") + mark)
    for trigger in decision.triggers:
        out.append(f"  Triggered by: {trigger.question_id} ({trigger.problem})")
    for warning in decision.warnings:
        out.append(f"  Warning: {warning}")
    return "\n".join(out)


def main(argv=None, base: Path = HERE) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--note", help="check only this note (its file name without .md)")
    args = parser.parse_args(argv)

    try:
        questions = load_questions(base / "questions.json")
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    names = note_names(base / "notes")
    if args.note:
        if args.note not in names:
            print(f'Error: no note named "{args.note}". Notes: {", ".join(names)}', file=sys.stderr)
            return 2
        names = [args.note]
    if not names:
        print("Error: no notes found in notes/", file=sys.stderr)
        return 2

    blocks = [format_decision(n, check_note(n, questions, base / "answers")) for n in names]
    print("\n\n".join(blocks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
