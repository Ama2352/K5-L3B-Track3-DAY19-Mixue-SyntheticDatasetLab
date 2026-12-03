import itertools
import json
import unittest
from io import BytesIO
from unittest.mock import patch

import env


class EnvironmentTests(unittest.TestCase):
    def test_reset_reproduces_task_for_same_seed(self):
        first = env.reset(0)
        self.assertEqual(set(first), {"id", "prompt", "answer"})
        self.assertEqual(first["id"], "seed-0")
        self.assertNotEqual(first["prompt"], env.reset(1)["prompt"])
        self.assertEqual(first, env.reset(0))

    def test_generated_constraints_are_satisfiable(self):
        for seed in range(20):
            with self.subTest(seed=seed):
                task = env.reset(seed)
                answer = task["answer"]
                allowed = answer["allowed_slots"]
                self.assertEqual(set(allowed), set("ABCDEF"))
                self.assertEqual(answer["n_slots"], 7)
                for choices in allowed.values():
                    self.assertTrue(choices)
                    self.assertTrue(set(choices) <= set(range(1, 8)))
                for before, after in answer["before"]:
                    self.assertIn(before, allowed)
                    self.assertIn(after, allowed)
                    self.assertNotEqual(before, after)
                for slots in itertools.product(*allowed.values()):
                    candidate = dict(zip(allowed, slots))
                    if len(set(slots)) == len(allowed) and all(
                        candidate[before] < candidate[after]
                        for before, after in answer["before"]
                    ):
                        break
                else:
                    self.fail(f"seed {seed} has no valid schedule")

    def test_step_preserves_raw_output_for_verifier(self):
        self.assertEqual(env.step("  invalid JSON\n"), "  invalid JSON\n")
        with self.assertRaises(TypeError):
            env.step({"A": 1})

    @patch("env.urlopen")
    def test_call_model_sends_only_prompt_and_returns_raw_output(self, urlopen):
        urlopen.return_value = BytesIO(b'{"response": " invalid "}')
        result = env.call_model("schedule it", model="local-model", seed=17)
        self.assertEqual(result, " invalid ")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/generate")
        self.assertEqual(json.loads(request.data), {
            "model": "local-model",
            "prompt": "schedule it",
            "format": "json",
            "stream": False,
            "options": {"seed": 17, "temperature": 0},
        })

    @patch("env.urlopen")
    def test_call_model_forwards_nonzero_temperature(self, urlopen):
        urlopen.return_value = BytesIO(b'{"response": "{}"}')
        env.call_model("schedule it", seed=17, temperature=0.7)
        self.assertEqual(
            json.loads(urlopen.call_args.args[0].data)["options"],
            {"seed": 17, "temperature": 0.7},
        )
