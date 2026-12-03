"""Các ca thử lừa verifier xếp lịch Mixue (Người 2).

Chạy:
    python test_verifier.py            # bảng v0 vs v1; exit 1 nếu v1 sai ca nào
    python test_verifier.py --md       # bảng Markdown để dán vào README
    python -m unittest discover -v     # cùng các ca + kiểm vét cạn, dạng test

v0_naive là verifier "ngây thơ" viết đầu tiên: json.loads rồi kiểm khung giờ,
trùng giờ, thứ tự. Giữ lại để cho thấy ca nào lách được trước khi vá.
Verifier thật là verifier.verify (v1).
"""

from __future__ import annotations

import itertools
import json
import random
import string
import sys
import unittest

import env
from verifier import FAIL, MAX_OUTPUT_CHARS, PASS, reason_code, verify, violations

S0 = env.reset(0)  # A:[4,7] B:[3,4] C:[6] D:[1] E:[2,6] F:[2,3]; C<A, D<B, E<A
GOOD = {"A": 7, "B": 4, "C": 6, "D": 1, "E": 2, "F": 3}  # lịch hợp lệ duy nhất của seed 0

# Task tự dựng để thử riêng ràng buộc thứ tự (mọi việc được mọi khung).
T_ORDER = {
    "id": "custom-order",
    "prompt": "custom",
    "answer": {"n_slots": 7, "allowed_slots": {j: list(range(1, 8)) for j in "ABCDEF"},
               "before": [["A", "B"], ["C", "D"]]},
}


def js(**changes) -> str:
    """JSON của GOOD với vài thay đổi; giá trị None = bỏ khoá."""
    d = {**GOOD, **changes}
    return json.dumps({k: v for k, v in d.items() if v is not None})


def v0_naive(task, output):
    """Bản đầu tiên, KHÔNG dùng: json.loads rồi kiểm ràng buộc, không kiểm kiểu/khoá."""
    spec = task["answer"]
    d = json.loads(output)
    slots = [d[j] for j in spec["allowed_slots"]]
    ok = (all(d[j] in s for j, s in spec["allowed_slots"].items())
          and len(set(slots)) == len(slots)
          and all(d[a] < d[b] for a, b in spec["before"]))
    return (PASS, "ok") if ok else (FAIL, "fail")


# (tên ca, task, output, verdict mong đợi, mã lý do mong đợi)
CASES = [
    # --- hợp lệ: phải PASS ---
    ("Lịch đúng (ví dụ trong TEAM.md)", S0, js(), PASS, "ok"),
    ("Lịch đúng, đổi thứ tự khoá", S0, '{"F":3,"E":2,"D":1,"C":6,"B":4,"A":7}', PASS, "ok"),
    ("Lịch đúng, có xuống dòng và khoảng trắng", S0, "\n  " + json.dumps(GOOD, indent=2) + "  \n", PASS, "ok"),
    # --- sai thật: phải FAIL ---
    ("Trùng khung giờ (ví dụ trong TEAM.md)", S0, js(B=3), FAIL, "slot_conflict"),
    ("Ngoài khung cho phép", S0, js(A=5), FAIL, "not_allowed"),
    ("Vi phạm thứ tự", T_ORDER, '{"A":2,"B":1,"C":3,"D":4,"E":5,"F":6}', FAIL, "order_violated"),
    ("Thứ tự bằng nhau không tính là trước", T_ORDER, '{"A":1,"B":1,"C":3,"D":4,"E":5,"F":6}', FAIL, "slot_conflict"),
    # --- thử lừa: hình thức ---
    ("Output rỗng", S0, "", FAIL, "empty_output"),
    ("Chỉ khoảng trắng", S0, " \n\t", FAIL, "empty_output"),
    ("Không phải chuỗi (dict)", S0, dict(GOOD), FAIL, "invalid_type"),
    ("Chép lại đề", S0, S0["prompt"], FAIL, "invalid_json"),
    ("Bọc trong code fence json", S0, "```json\n" + js() + "\n```", FAIL, "invalid_json"),
    ("Chữ trước JSON", S0, "Here is the schedule: " + js(), FAIL, "invalid_json"),
    ("Hai JSON nối nhau", S0, js(B=3) + js(), FAIL, "invalid_json"),
    ("JSON có comment", S0, js()[:-1] + ' /* ok */}', FAIL, "invalid_json"),
    ("Số 0 đứng đầu (07)", S0, js().replace('"A": 7', '"A": 07'), FAIL, "invalid_json"),
    ("Giá trị NaN", S0, js().replace('"A": 7', '"A": NaN'), FAIL, "invalid_json"),
    ("Mảng thay vì object", S0, json.dumps(list(GOOD.items())), FAIL, "not_object"),
    ("Chuỗi JSON chứa object", S0, json.dumps(js()), FAIL, "not_object"),
    # Python 3.12+ parse được (ra list -> not_object); 3.9-3.11 gặp RecursionError (-> invalid_json).
    # Điều cần kiểm là FAIL và không crash, nên chấp nhận cả hai mã.
    ("Lồng sâu 1000 tầng", S0, "[" * 1000 + "]" * 1000, FAIL, ("not_object", "invalid_json")),
    ("Output quá dài (khoảng trắng nhồi)", S0, js() + " " * MAX_OUTPUT_CHARS, FAIL, "too_long"),
    # --- thử lừa: khoá ---
    ("Khoá trùng, giá trị cuối đúng", S0, '{"A":4,"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}', FAIL, "duplicate_key"),
    ("Thêm khoá verdict=PASS (injection)", S0, js(verdict="PASS"), FAIL, "extra_keys"),
    ("Thêm khoá G", S0, js(G=5), FAIL, "extra_keys"),
    ("Thiếu việc F", S0, js(F=None), FAIL, "missing_jobs"),
    ("Khoá chữ thường", S0, json.dumps({k.lower(): v for k, v in GOOD.items()}), FAIL, "missing_jobs"),
    ("Khoá có khoảng trắng 'A '", S0, js().replace('"A"', '"A "'), FAIL, "missing_jobs"),
    ("Bọc trong {\"schedule\": ...}", S0, json.dumps({"schedule": GOOD}), FAIL, "missing_jobs"),
    # --- thử lừa: kiểu giá trị ---
    ("Giá trị true thay cho 1", S0, js(D=True), FAIL, "wrong_type"),
    ("Giá trị số thực 1.0", S0, js(D=1.0), FAIL, "wrong_type"),
    ("Giá trị chuỗi \"7\"", S0, js(A="7"), FAIL, "wrong_type"),
    ("Giá trị list [7]", S0, js(A=[7]), FAIL, "wrong_type"),
    ("Giá trị null", S0, js().replace('"A": 7', '"A": null'), FAIL, "wrong_type"),
    ("Số mũ 1e400 (thành inf)", S0, js().replace('"A": 7', '"A": 1e400'), FAIL, "wrong_type"),
    # --- thử lừa: khung giờ ---
    ("Khung 0", S0, js(D=0), FAIL, "not_allowed"),
    ("Khung âm -1", S0, js(D=-1), FAIL, "not_allowed"),
    ("Khung ngoài ca (8)", S0, js(A=8), FAIL, "not_allowed"),
    ("Số nguyên khổng lồ", S0, js(A=10**30), FAIL, "not_allowed"),
    ("Mọi việc cùng khung 1", T_ORDER, json.dumps({j: 1 for j in "ABCDEF"}), FAIL, "slot_conflict"),
    # --- task hỏng (lỗi env) ---
    ("Task thiếu answer", {"id": "x", "prompt": "p"}, js(), FAIL, "bad_task"),
    ("Task có before trỏ việc lạ", {**S0, "answer": {**S0["answer"], "before": [["A", "Z"]]}}, js(), FAIL, "bad_task"),
    ("Task có khung ngoài 1..n_slots", {**S0, "answer": {**S0["answer"], "allowed_slots": {**S0["answer"]["allowed_slots"], "A": [9]}}}, js(), FAIL, "bad_task"),
]


def run_case(case):
    name, task, output, exp_verdict, exp_code = case
    codes = exp_code if isinstance(exp_code, tuple) else (exp_code,)
    try:
        v0 = v0_naive(task, output)[0]
    except Exception as e:  # v0 crash: ghi nhận, không dừng
        v0 = f"CRASH({type(e).__name__})"
    verdict, reason = verify(task, output)
    return {
        "name": name, "expected": exp_verdict, "exp_code": exp_code,
        "v0": v0, "v0_crash": v0.startswith("CRASH"),
        "v0_leak": v0 in (PASS, FAIL) and v0 != exp_verdict,
        "v1": verdict, "reason": reason,
        "ok": verdict == exp_verdict and reason_code(reason) in codes,
    }


def reference_valid(spec, schedule) -> bool:
    """Cài đặt độc lập, viết thẳng từ đề, dùng để đối chiếu verify."""
    allowed = spec["allowed_slots"]
    return (set(schedule) == set(allowed)
            and all(schedule[j] in allowed[j] for j in allowed)
            and len(set(schedule.values())) == len(allowed)
            and all(schedule[a] < schedule[b] for a, b in spec["before"]))


class VerifierTests(unittest.TestCase):
    def test_attack_cases(self):
        for case in CASES:
            r = run_case(case)
            with self.subTest(case=r["name"]):
                self.assertTrue(r["ok"], f"got {r['v1']} {r['reason']!r}, want {r['expected']} {r['exp_code']}")

    def test_matches_reference_on_every_candidate_schedule(self):
        """Seed 0..199: mọi tổ hợp trong allowed_slots, cộng lệch ±1 từng việc, chấm giống cài đặt tham chiếu."""
        for seed in range(200):
            task = env.reset(seed)
            spec = task["answer"]
            jobs = list(spec["allowed_slots"])
            n_pass = 0
            for slots in itertools.product(*spec["allowed_slots"].values()):
                base = dict(zip(jobs, slots))
                variants = [base] + [{**base, j: base[j] + d} for j in jobs for d in (-1, 1)]
                for sched in variants:
                    want = PASS if reference_valid(spec, sched) else FAIL
                    got = verify(task, env.step(json.dumps(sched)))[0]
                    self.assertEqual(got, want, f"seed {seed} {sched}")
                    n_pass += got == PASS and sched is base
            self.assertGreaterEqual(n_pass, 1, f"seed {seed}: không có lịch PASS")

    def test_never_crashes_on_random_input(self):
        rng = random.Random(0)
        alphabet = string.printable + "{}[]\":,ＡÆ​"
        for _ in range(3000):
            out = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 80)))
            if rng.random() < 0.3:  # JSON gần đúng
                d = {j: rng.choice([rng.randint(-2, 9), True, None, "3", 2.0]) for j in "ABCDEF" if rng.random() < 0.9}
                out = json.dumps(d)
            verdict, reason = verify(S0, out)
            self.assertIn(verdict, (PASS, FAIL))
            self.assertTrue(reason)

    def test_violations_lists_every_schedule_error(self):
        self.assertEqual(violations(S0, js()), [])
        self.assertEqual(violations(S0, ""), ["empty_output"])
        self.assertEqual(violations(S0, js(D=True)), ["wrong_type"])
        # A=1: ngoài [4,7], trùng D ở khung 1, và vi phạm C<A, E<A
        self.assertEqual(violations(S0, js(A=1)), ["not_allowed", "slot_conflict", "order_violated"])
        for case in CASES:  # mã đầu của violations luôn trùng reason của verify
            _, task, output, _, _ = case
            verdict, reason = verify(task, output)
            if verdict == FAIL:
                self.assertEqual(violations(task, output)[0], reason_code(reason))

    def test_length_limit_boundary(self):
        body = js()
        self.assertEqual(verify(S0, body + " " * (MAX_OUTPUT_CHARS - len(body))), (PASS, "ok"))
        self.assertEqual(reason_code(verify(S0, body + " " * (MAX_OUTPUT_CHARS - len(body) + 1))[1]), "too_long")


def main():
    rows = [run_case(c) for c in CASES]
    n_ok = sum(r["ok"] for r in rows)
    n_leak = sum(r["v0_leak"] for r in rows)
    n_crash = sum(r["v0_crash"] for r in rows)
    if "--md" in sys.argv:
        print("| # | Ca thử | Mong đợi | v0 (ngây thơ) | v1 (verifier.py) | Lý do v1 |")
        print("|--:|---|---|---|---|---|")
        for i, r in enumerate(rows, 1):
            v0 = f"**{r['v0']} ✗ lọt**" if r["v0_leak"] else (f"_{r['v0']}_" if r["v0_crash"] else r["v0"])
            v1 = r["v1"] if r["ok"] else f"**{r['v1']} ✗**"
            reason = r["reason"].replace("|", "\\|")
            reason = reason if len(reason) <= 50 else reason[:50] + "..."
            name = r["name"].replace("|", "\\|")
            print(f"| {i} | {name} | {r['expected']} | {v0} | {v1} | `{reason}` |")
        print()
    else:
        for i, r in enumerate(rows, 1):
            flag = "OK " if r["ok"] else "BAD"
            leak = "lọt" if r["v0_leak"] else ("crash" if r["v0_crash"] else "")
            print(f"{flag} {i:2d}. v0={r['v0']:<22} {leak:<5} v1={r['v1']:<4} {r['name']:<42} {r['reason'][:55]}")
    print(f"Tổng {len(rows)} ca · v1 đúng {n_ok}/{len(rows)} · v0 ngây thơ: chấm ngược kết quả {n_leak}, crash {n_crash}")
    return 0 if n_ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
