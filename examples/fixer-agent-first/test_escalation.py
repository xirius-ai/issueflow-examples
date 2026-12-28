import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import escalation
from escalation import PERSON, Role, load_problems, load_roles, solve

HERE = Path(__file__).resolve().parent

EXPECTED = {
    "typo-in-error-message": "worker",
    "test-fails-after-rename": "worker",
    "config-file-is-read-only": "fixer",
    "missing-api-base-url": "fixer",
    "cannot-install-package": "fixer",
    "model-quota-used-up": PERSON,
}


class SampleFiles(unittest.TestCase):
    def setUp(self):
        self.roles = load_roles(HERE / "roles.json")
        self.problems = load_problems(HERE / "problems.json")
        self.outcomes = {o.problem_id: o for o in (solve(p, self.roles) for p in self.problems)}

    def test_each_sample_problem_is_solved_by_the_expected_role(self):
        self.assertEqual({k: o.solved_by for k, o in self.outcomes.items()}, EXPECTED)

    def test_only_the_quota_reaches_the_person(self):
        reached = [k for k, o in self.outcomes.items() if o.solved_by == PERSON]
        self.assertEqual(reached, ["model-quota-used-up"])

    def test_a_worker_problem_never_reaches_the_fixer_or_the_person(self):
        outcome = self.outcomes["typo-in-error-message"]
        self.assertEqual(outcome.solved_by, "worker")
        self.assertEqual(outcome.skipped, ())

    def test_a_fixer_problem_was_first_tried_by_the_worker_only(self):
        outcome = self.outcomes["missing-api-base-url"]
        self.assertEqual(len(outcome.skipped), 1)
        self.assertTrue(outcome.skipped[0].startswith("worker"))


class Rule(unittest.TestCase):
    def roles(self, worker, fixer):
        return [Role("worker", "", tuple(worker), ""), Role("fixer", "", tuple(fixer), "")]

    def test_a_problem_reaches_the_person_only_when_the_fixer_cannot_solve_it(self):
        problem = {"id": "p", "title": "t", "needs": "permission:deploy"}
        self.assertEqual(solve(problem, self.roles([], ["permission:*"])).solved_by, "fixer")
        self.assertEqual(solve(problem, self.roles([], ["setting:*"])).solved_by, PERSON)

    def test_the_first_role_that_holds_the_permission_wins(self):
        problem = {"id": "p", "title": "t", "needs": "code:edit"}
        self.assertEqual(solve(problem, self.roles(["code:edit"], ["code:edit"])).solved_by, "worker")

    def test_a_wildcard_covers_its_own_kind_only(self):
        role = Role("r", "", ("permission:*",), "")
        self.assertTrue(role.holds("permission:write-config"))
        self.assertFalse(role.holds("permissions:write-config"))
        self.assertFalse(role.holds("setting:permission"))

    def test_a_malformed_problem_goes_to_the_person(self):
        roles = self.roles(["*"], ["*"])
        for bad in ("text", 7, {}, {"id": "x"}, {"id": "x", "needs": 5}, {"id": "x", "needs": "nocolon"}):
            with self.subTest(bad=bad):
                self.assertEqual(solve(bad, roles).solved_by, PERSON)

    def test_an_unknown_kind_goes_to_the_person(self):
        problem = {"id": "x", "title": "t", "needs": "teleport:moon"}
        self.assertEqual(solve(problem, load_roles(HERE / "roles.json")).solved_by, PERSON)


class EditingTheFiles(unittest.TestCase):
    def write(self, folder, name, data):
        path = Path(folder) / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def run_main(self, problems, roles):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = escalation.main(["--problems", str(problems), "--roles", str(roles)])
        return code, out.getvalue(), err.getvalue()

    def test_adding_a_problem_needs_no_code_change(self):
        roles = json.loads((HERE / "roles.json").read_text(encoding="utf-8"))
        problems = json.loads((HERE / "problems.json").read_text(encoding="utf-8"))
        problems.append({"id": "new-one", "title": "A new problem", "needs": "setting:NEW_FLAG"})
        with tempfile.TemporaryDirectory() as folder:
            code, out, _ = self.run_main(self.write(folder, "p.json", problems), self.write(folder, "r.json", roles))
        self.assertEqual(code, 0)
        self.assertIn("new-one: solved by fixer", out)
        self.assertIn("7 problems. 1 reached you.", out)

    def test_widening_the_fixer_moves_a_problem_off_the_person(self):
        roles = json.loads((HERE / "roles.json").read_text(encoding="utf-8"))
        roles["roles"][1]["can"].append("payment:quota")
        problems = json.loads((HERE / "problems.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as folder:
            code, out, _ = self.run_main(self.write(folder, "p.json", problems), self.write(folder, "r.json", roles))
        self.assertEqual(code, 0)
        self.assertIn("model-quota-used-up: solved by fixer", out)
        self.assertIn("6 problems. 0 reached you.", out)

    def test_unreadable_files_stop_with_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            code, _, err = self.run_main(bad, HERE / "roles.json")
            self.assertEqual(code, 2)
            self.assertIn("Error:", err)
            code, _, err = self.run_main(HERE / "problems.json", bad)
            self.assertEqual(code, 2)

    def test_role_names_must_be_unique_and_not_the_person(self):
        with tempfile.TemporaryDirectory() as folder:
            for roles in (
                {"roles": [{"name": "a", "can": []}, {"name": "a", "can": []}]},
                {"roles": [{"name": PERSON, "can": []}]},
                {"roles": []},
            ):
                with self.subTest(roles=roles), self.assertRaises(ValueError):
                    load_roles(self.write(folder, "r.json", roles))


if __name__ == "__main__":
    unittest.main()
