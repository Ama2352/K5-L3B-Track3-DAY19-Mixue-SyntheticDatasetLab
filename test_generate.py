import unittest

from env import reset
from generate import run
from verifier import verify


class DatasetTests(unittest.TestCase):
    def test_real_verifier_routes_pass_and_fail_to_different_splits(self):
        valid = '{"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}'
        collision = '{"A":7,"B":3,"C":6,"D":1,"E":2,"F":3}'
        outputs = iter([valid, collision])

        kept, rejected, stats = run(1, 2, 0, reset, lambda *_: next(outputs), verify)

        self.assertEqual([row["output"] for row in kept], [valid])
        self.assertEqual([row["output"] for row in rejected], [collision])
        self.assertEqual(rejected[0]["verdict"], "FAIL")
        self.assertEqual(stats["tasks_with_pass_and_fail"], 1)
        self.assertEqual(stats["reject_reasons"], {"slot_conflict": 1})


GOOD = '{"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}'  # lịch đúng của seed 0 (TEAM.md)


class Person3Tests(unittest.TestCase):
    def test_fail_strings_are_never_kept_and_violations_counted(self):
        import verifier
        outputs = ["", '{"A":1}', "oops", GOOD]
        kept, rejected, stats = run(
            1, 4, 0, reset, lambda p, s: outputs[s % 4], verify, verifier.violations)
        self.assertEqual([r["output"] for r in kept], [GOOD])
        self.assertEqual(stats["reject_reasons"], {"empty_output": 1, "missing_jobs": 1, "invalid_json": 1})
        self.assertEqual(sum(stats["all_violations"].values()), 3)

    def test_verifier_crash_is_rejected(self):
        def boom(task, output):
            raise RuntimeError("x")
        kept, rejected, _ = run(1, 1, 0, reset, lambda p, s: GOOD, boom)
        self.assertEqual(kept, [])
        self.assertTrue(rejected[0]["reason"].startswith("verifier_error"))

    def test_dedup_ignores_whitespace_and_key_order(self):
        from generate import dedup
        rows = [{"id": "seed-0", "output": GOOD},
                {"id": "seed-0", "output": '{ "F":3,"E":2,"D":1,"C":6,"B":4,"A":7 }'},
                {"id": "seed-1", "output": GOOD}]
        self.assertEqual(dedup(rows), [rows[0], rows[2]])


if __name__ == "__main__":
    unittest.main()
