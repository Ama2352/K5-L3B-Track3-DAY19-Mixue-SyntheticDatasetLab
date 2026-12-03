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
