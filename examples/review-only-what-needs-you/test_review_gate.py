import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import review_gate
from review_gate import CONTINUE, NEEDS_YOU, decide

HERE = Path(__file__).resolve().parent

QUESTIONS = [
    {"id": "pays", "question": "Does it affect billing or cost?"},
    {"id": "security", "question": "Does it touch security?"},
]


def answers(**given):
    return {k: {"answer": v, "reason": f"because {k}"} for k, v in given.items()}


class DecideTests(unittest.TestCase):
    def test_all_no_continues(self):
        decision = decide(QUESTIONS, answers(pays="no", security="no"))
        self.assertEqual(decision.verdict, CONTINUE)
        self.assertEqual(decision.triggers, [])

    def test_answers_ignore_case_and_spaces(self):
        decision = decide(QUESTIONS, answers(pays=" No ", security="NO"))
        self.assertEqual(decision.verdict, CONTINUE)

    def test_any_yes_stops_and_names_the_question(self):
        decision = decide(QUESTIONS, answers(pays="no", security="yes"))
        self.assertEqual(decision.verdict, NEEDS_YOU)
        self.assertEqual([t.question_id for t in decision.triggers], ["security"])
        self.assertEqual(decision.triggers[0].reason, "because security")

    def test_missing_answer_stops(self):
        decision = decide(QUESTIONS, answers(pays="no"))
        self.assertEqual(decision.verdict, NEEDS_YOU)
        self.assertEqual(decision.triggers[0].question_id, "security")
        self.assertEqual(decision.triggers[0].problem, "answer missing")

    def test_empty_answer_stops_as_missing(self):
        for empty in ("", "   ", None):
            with self.subTest(empty=empty):
                decision = decide(QUESTIONS, answers(pays="no", security=empty))
                self.assertEqual(decision.verdict, NEEDS_YOU)
                self.assertEqual(decision.triggers[0].problem, "answer missing")

    def test_unclear_answer_stops(self):
        for unclear in ("maybe", "probably not", "n/a", 0, False, ["no"]):
            with self.subTest(unclear=unclear):
                decision = decide(QUESTIONS, answers(pays="no", security=unclear))
                self.assertEqual(decision.verdict, NEEDS_YOU)
                self.assertEqual(decision.triggers[0].problem, "answer unclear")

    def test_entry_that_is_not_an_object_stops(self):
        decision = decide(QUESTIONS, {"pays": "no", "security": {"answer": "no"}})
        self.assertEqual(decision.verdict, NEEDS_YOU)
        self.assertEqual(decision.triggers[0].question_id, "pays")

    def test_empty_answers_stop(self):
        decision = decide(QUESTIONS, {})
        self.assertEqual(decision.verdict, NEEDS_YOU)
        self.assertEqual(len(decision.triggers), 2)

    def test_unknown_answer_is_ignored_with_a_warning(self):
        given = answers(pays="no", security="no", colour="yes")
        decision = decide(QUESTIONS, given)
        self.assertEqual(decision.verdict, CONTINUE)
        self.assertEqual(len(decision.warnings), 1)
        self.assertIn("colour", decision.warnings[0])

    def test_unknown_answer_never_covers_a_missing_one(self):
        decision = decide(QUESTIONS, answers(pays="no", colour="no"))
        self.assertEqual(decision.verdict, NEEDS_YOU)


class FolderTests(unittest.TestCase):
    """The rule applied to files on disk, with no code change between cases."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        (self.base / "notes").mkdir()
        (self.base / "answers").mkdir()
        self.write_questions(QUESTIONS)
        self.add_note("small", answers(pays="no", security="no"))

    def write_questions(self, questions):
        (self.base / "questions.json").write_text(json.dumps(questions), encoding="utf-8")

    def add_note(self, name, given=None, raw=None):
        (self.base / "notes" / f"{name}.md").write_text(f"# {name}\n", encoding="utf-8")
        if raw is not None:
            (self.base / "answers" / f"{name}.json").write_text(raw, encoding="utf-8")
        elif given is not None:
            (self.base / "answers" / f"{name}.json").write_text(json.dumps(given), encoding="utf-8")

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = review_gate.main(list(argv), base=self.base)
        return code, out.getvalue(), err.getvalue()

    def verdict(self, name):
        questions = review_gate.load_questions(self.base / "questions.json")
        return review_gate.check_note(name, questions, self.base / "answers").verdict

    def test_note_with_no_answers_file_stops(self):
        self.add_note("no-answers")
        self.assertEqual(self.verdict("no-answers"), NEEDS_YOU)

    def test_malformed_answers_file_stops(self):
        self.add_note("broken", raw="{not json")
        self.assertEqual(self.verdict("broken"), NEEDS_YOU)

    def test_empty_answers_file_stops(self):
        self.add_note("empty", given={})
        self.assertEqual(self.verdict("empty"), NEEDS_YOU)

    def test_answers_file_that_is_a_list_stops(self):
        self.add_note("listy", raw='["no", "no"]')
        self.assertEqual(self.verdict("listy"), NEEDS_YOU)

    def test_adding_a_note_with_answers_needs_no_code_change(self):
        self.add_note("risky", answers(pays="no", security="yes"))
        self.assertEqual(self.verdict("small"), CONTINUE)
        self.assertEqual(self.verdict("risky"), NEEDS_YOU)
        code, out, _ = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("risky: needs you", out)
        self.assertIn("small: continues", out)

    def test_adding_a_question_changes_the_result_with_no_code_change(self):
        self.assertEqual(self.verdict("small"), CONTINUE)
        self.write_questions(QUESTIONS + [{"id": "data", "question": "Does it move user data?"}])
        self.assertEqual(self.verdict("small"), NEEDS_YOU)  # no answer yet
        self.add_note("small", answers(pays="no", security="no", data="no"))
        self.assertEqual(self.verdict("small"), CONTINUE)

    def test_changing_a_question_text_shows_in_the_output(self):
        self.write_questions([{"id": "pays", "question": "Is money involved?"},
                              {"id": "security", "question": "Does it touch security?"}])
        _, out, _ = self.run_main()
        self.assertIn("Is money involved?", out)

    def test_output_names_the_triggering_answer_and_reason(self):
        self.add_note("risky", answers(pays="yes", security="no"))
        _, out, _ = self.run_main("--note", "risky")
        self.assertIn("risky: needs you", out)
        self.assertIn("Triggered by: pays (answered yes)", out)
        self.assertIn("because pays", out)
        self.assertNotIn("small", out)

    def test_unknown_note_is_an_error(self):
        code, _, err = self.run_main("--note", "nope")
        self.assertEqual(code, 2)
        self.assertIn("nope", err)

    def test_bad_questions_file_is_an_error(self):
        for bad in ("{", "[]", '[{"id": "a"}]', '[{"id":"a","question":"q"},{"id":"a","question":"r"}]'):
            with self.subTest(bad=bad):
                (self.base / "questions.json").write_text(bad, encoding="utf-8")
                code, _, err = self.run_main()
                self.assertEqual(code, 2)
                self.assertIn("Error:", err)


class ShippedExampleTests(unittest.TestCase):
    """End to end on the two notes that ship with the example."""

    def setUp(self):
        self.questions = review_gate.load_questions(HERE / "questions.json")

    def check(self, name):
        return review_gate.check_note(name, self.questions, HERE / "answers")

    def test_every_note_has_an_answers_file(self):
        for name in review_gate.note_names(HERE / "notes"):
            with self.subTest(note=name):
                self.assertTrue((HERE / "answers" / f"{name}.json").is_file())

    def test_button_rename_continues(self):
        decision = self.check("rename-button")
        self.assertEqual(decision.verdict, CONTINUE)
        self.assertEqual(decision.warnings, [])

    def test_billing_change_needs_you(self):
        decision = self.check("change-billing-table")
        self.assertEqual(decision.verdict, NEEDS_YOU)
        self.assertEqual([t.question_id for t in decision.triggers], ["pays"])

    def test_cli_prints_both_results(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = review_gate.main([])
        self.assertEqual(code, 0)
        self.assertIn("rename-button: continues", out.getvalue())
        self.assertIn("change-billing-table: needs you", out.getvalue())


if __name__ == "__main__":
    unittest.main()
