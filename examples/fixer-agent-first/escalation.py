"""Send each problem up a ladder: worker, then fixer, then you.

Rule: the first role that holds the permission a problem needs solves it. If no
role holds it, it goes to you, and you are the end of the ladder. A problem or
a roles file that cannot be read also goes to you: when in doubt, a person looks.

The problems and the roles are plain files next to this script. Edit them and
run again; no code changes.

Run:  python escalation.py [--problems FILE] [--roles FILE]
"""

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

PERSON = "you"

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Role:
    name: str
    scope: str
    can: tuple[str, ...]
    cannot: str

    def holds(self, needs: str) -> bool:
        """True if one of the role's permissions covers `needs`.

        A permission is `kind:detail`. `kind:*` covers every detail of a kind.
        """
        for permission in self.can:
            if permission == needs:
                return True
            if permission.endswith(":*") and needs.startswith(permission[:-1]):
                return True
        return False


@dataclass(frozen=True)
class Outcome:
    problem_id: str
    title: str
    needs: str
    solved_by: str
    # One line per role that was asked and could not solve it.
    skipped: tuple[str, ...] = ()
    note: str = ""


def load_roles(path: Path) -> list[Role]:
    """Read the ladder, in order. Raises ValueError if it cannot be used."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read roles from {path.name}: {error}") from error
    entries = data.get("roles") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError(f'{path.name} must hold a non-empty "roles" list')
    roles, seen = [], set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"].strip():
            raise ValueError(f'{path.name}: each role needs a "name"')
        name = entry["name"].strip()
        if name == PERSON or name in seen:
            raise ValueError(f'{path.name}: the role name "{name}" is reserved or appears twice')
        can = entry.get("can")
        if not isinstance(can, list) or not all(isinstance(p, str) and p.strip() for p in can):
            raise ValueError(f'{path.name}: role "{name}" needs "can" as a list of permissions')
        seen.add(name)
        roles.append(
            Role(
                name=name,
                scope=str(entry.get("scope", "")),
                can=tuple(p.strip() for p in can),
                cannot=str(entry.get("cannot", "")),
            )
        )
    return roles


def load_problems(path: Path) -> list:
    """Read the problem list. Raises ValueError if the file cannot be used."""
    try:
        problems = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read problems from {path.name}: {error}") from error
    if not isinstance(problems, list) or not problems:
        raise ValueError(f"{path.name} must be a non-empty list of problems")
    return problems


def solve(problem, roles: list[Role]) -> Outcome:
    """Walk the ladder for one problem."""
    if not isinstance(problem, dict):
        return Outcome("(unreadable)", "", "", PERSON, note="the problem is not an object")
    problem_id = str(problem.get("id") or "(no id)")
    title = str(problem.get("title") or "")
    needs = problem.get("needs")
    if not isinstance(needs, str) or ":" not in needs.strip():
        return Outcome(problem_id, title, str(needs or ""), PERSON, note='"needs" is missing or not "kind:detail"')
    needs = needs.strip()

    skipped = []
    for role in roles:
        if role.holds(needs):
            return Outcome(problem_id, title, needs, role.name, tuple(skipped))
        skipped.append(f"{role.name} cannot: {role.cannot}" if role.cannot else f"{role.name} cannot")
    return Outcome(problem_id, title, needs, PERSON, tuple(skipped), note="no role holds this permission")


def format_outcome(outcome: Outcome) -> str:
    out = [f"{outcome.problem_id}: solved by {outcome.solved_by}"]
    if outcome.title:
        out.append(f"  problem: {outcome.title}")
    if outcome.needs:
        out.append(f"  needs: {outcome.needs}")
    for line in outcome.skipped:
        out.append(f"  {line}")
    if outcome.note:
        out.append(f"  stopped here because: {outcome.note}")
    return "\n".join(out)


def summary(outcomes: list[Outcome]) -> str:
    reached = [o for o in outcomes if o.solved_by == PERSON]
    line = f"{len(outcomes)} problems. {len(reached)} reached you."
    if reached:
        line += " Yours: " + ", ".join(o.problem_id for o in reached) + "."
    return line


def main(argv=None, base: Path = HERE) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--problems", type=Path, default=base / "problems.json")
    parser.add_argument("--roles", type=Path, default=base / "roles.json")
    args = parser.parse_args(argv)

    try:
        roles = load_roles(args.roles)
        problems = load_problems(args.problems)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    outcomes = [solve(p, roles) for p in problems]
    print("\n\n".join(format_outcome(o) for o in outcomes))
    print()
    print(summary(outcomes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
