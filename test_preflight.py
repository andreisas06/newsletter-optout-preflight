import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from preflight import check, load, main

EX = Path(__file__).parent / "examples"

class TestPreflight(unittest.TestCase):
    def test_new_optout_halts_restore(self):
        r = check(EX/"candidates.csv", EX/"prior.csv", EX/"new.csv")
        self.assertEqual((r["candidate_unique"], r["newly_suppressed_in_candidates"],
                          r["remaining_after_known_suppressions"]), (3, 1, 2))
        self.assertFalse(r["check_passed"])

    def test_corrected_file_passes_only_this_check(self):
        self.assertTrue(check(EX/"verified.csv", EX/"prior.csv", EX/"new.csv")["check_passed"])

    def test_overlapping_suppressions_count_once_and_no_alias_folding(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            active, previous, new = (folder/i for i in ("a.csv", "p.csv", "n.csv"))
            active.write_text("Email\n A@example.invalid \na@example.invalid\na+other@example.invalid\n")
            previous.write_text("Email Address\na@example.invalid\n")
            new.write_text("email\nA@example.invalid\n")
            r = check(active, previous, new)
            self.assertEqual(r["candidate_duplicates"], 1)
            self.assertEqual(r["previously_suppressed_in_candidates"], 1)
            self.assertEqual(r["newly_suppressed_in_candidates"], 0)
            self.assertEqual(r["remaining_after_known_suppressions"], 1)

    def test_bad_rows_stop_without_echoing_address(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"bad.csv"
            p.write_text("Email\nprivate-marker\n")
            with self.assertRaisesRegex(ValueError, "malformed email"):
                load(p)
            error = io.StringIO()
            with contextlib.redirect_stderr(error), self.assertRaises(SystemExit) as result:
                main(["--candidates", str(p), "--prior", str(EX/"prior.csv"), "--new", str(EX/"new.csv")])
            self.assertEqual(result.exception.code, 2)
            self.assertNotIn("private-marker", error.getvalue())

if __name__ == "__main__":
    unittest.main()
