"""Sinh -> chấm -> lọc. Phần của Người 3.

Hợp đồng với hai file còn lại:
  env.py      : reset(seed) -> {"id": str, "prompt": str, "answer": {...}}
                call_model(prompt, *, model=..., seed=..., temperature=...) -> str
  verifier.py : verify(task, output) -> ("PASS" | "FAIL", reason: str)

Chạy:
  python generate.py --n 50 --k 4 --seed 0            # env/verifier thật
  python generate.py --n 20 --k 4 --mock --out /tmp/x # thử vòng lặp, không cần model
Kiểm lại số:  wc -l data/kept.jsonl data/rejected.jsonl ; cat data/stats.json
"""
import argparse
import json
import random
from collections import Counter
from pathlib import Path

from verifier import FAIL, PASS, reason_code


def mock_parts():
    """Env/model/verifier giả: phép cộng, model đúng khoảng 50%."""
    def reset(seed):
        r = random.Random(seed)
        a, b = r.randint(10, 99), r.randint(10, 99)
        return {"id": f"seed-{seed}", "prompt": f"{a} + {b} = ?", "answer": a + b}

    def ask_model(prompt, seed):
        r = random.Random(seed)
        a, b = (int(x) for x in prompt.split(" = ")[0].split(" + "))
        return r.choice([str(a + b), str(a + b + 1), "không biết", ""])

    def verify(task, output):
        if not output.strip():
            return FAIL, "empty_output"
        if not output.strip().lstrip("-").isdigit():
            return FAIL, "wrong_type"
        if int(output) != task["answer"]:
            return FAIL, "wrong_answer"
        return PASS, "ok"

    return reset, ask_model, verify


def run(n, k, seed, reset, ask_model, verify):
    kept, rejected, ids = [], [], []
    for i in range(n):
        task = reset(seed + i)
        ids.append(task["id"])
        for j in range(k):
            # Đổi seed model theo lượt, giữ nguyên đề trong cả vòng lặp.
            output = ask_model(task["prompt"], seed * 100_000 + i * 1000 + j)
            try:
                verdict, reason = verify(task, output)
            except Exception as e:
                verdict, reason = FAIL, f"verifier_error: {type(e).__name__}: {e}"
            row = {**task, "attempt": j, "output": output,
                   "verdict": verdict, "reason": reason}
            (kept if verdict == PASS else rejected).append(row)

    per_task = Counter()  # số lượt PASS của mỗi task
    for r in kept:
        per_task[r["id"]] += 1
    mixed = sum(1 for t in ids if 0 < per_task[t] < k)
    stats = {
        "seed": seed, "tasks": n, "attempts_per_task": k,
        "generated": n * k, "kept": len(kept), "rejected": len(rejected),
        "pass_rate": round(len(kept) / (n * k), 3) if n * k else 0,
        "tasks_with_pass_and_fail": mixed,
        "reject_reasons": dict(Counter(reason_code(r["reason"]) for r in rejected).most_common()),
    }
    assert stats["kept"] + stats["rejected"] == stats["generated"]
    return kept, rejected, stats


def save(out, kept, rejected, stats):
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("kept", kept), ("rejected", rejected)):
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=50, help="số task")
    p.add_argument("--k", type=int, default=4, help="số lượt chạy mỗi task")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="data")
    p.add_argument("--mock", action="store_true", help="dùng env/model/verifier giả")
    p.add_argument("--model", help="tên model Ollama, mặc định theo env.DEFAULT_MODEL")
    p.add_argument("--temperature", type=float, default=0.7, help="nhiệt độ lấy mẫu Ollama")
    a = p.parse_args()

    if a.mock:
        reset, ask_model, verify = mock_parts()
    else:
        from env import DEFAULT_MODEL, call_model, reset
        from verifier import verify

        model = a.model or DEFAULT_MODEL

        def ask_model(prompt, seed):
            return call_model(prompt, model=model, seed=seed, temperature=a.temperature)

    kept, rejected, stats = run(a.n, a.k, a.seed, reset, ask_model, verify)
    if not a.mock:
        stats.update(model=model, temperature=a.temperature)
    save(Path(a.out), kept, rejected, stats)

    print(f"| Sinh | Giữ (PASS) | Loại (FAIL) | Pass rate | Task có cả PASS lẫn FAIL |")
    print(f"|---|---|---|---|---|")
    print(f"| {stats['generated']} | {stats['kept']} | {stats['rejected']} | "
          f"{stats['pass_rate']:.1%} | {stats['tasks_with_pass_and_fail']}/{stats['tasks']} |")
    print("\nLý do loại:")
    for reason, c in stats["reject_reasons"].items():
        print(f"- {reason}: {c}")
    print(f"\nĐã ghi {a.out}/kept.jsonl, {a.out}/rejected.jsonl, {a.out}/stats.json")


if __name__ == "__main__":
    main()
