"""Sinh -> chấm -> lọc. Phần của Người 3.

Hợp đồng với hai file còn lại:
  env.py      : reset(seed) -> {"id": str, "prompt": str, "answer": {...}}
                call_model(prompt, *, model=..., seed=..., temperature=...) -> str
  verifier.py : verify(task, output) -> ("PASS" | "FAIL", reason: str)

Chạy:
  python generate.py --n 50 --k 4 --seed 0 --temperature 0.7 --model qwen2.5:1.5b
  python generate.py --n 20 --k 4 --mock --out /tmp/x # thử vòng lặp, không cần model
  python generate.py --dedup data                     # khử trùng dữ liệu có sẵn, không gọi model
Ra: data/kept.jsonl (mọi lượt PASS), data/rejected.jsonl, data/dataset.jsonl (PASS đã khử trùng), data/stats.json
Kiểm lại số:  wc -l data/*.jsonl ; cat data/stats.json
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


def run(n, k, seed, reset, ask_model, verify, violations=None):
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
            if violations and verdict != PASS:  # reason chỉ có lỗi đầu; violations có đủ
                row["violations"] = violations(task, output)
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
        # một output FAIL có thể vi phạm nhiều điều kiện cùng lúc
        "all_violations": dict(Counter(v for r in rejected for v in r.get("violations", [])).most_common()),
        "dataset_unique": len(dedup(kept)),
    }
    assert stats["kept"] + stats["rejected"] == stats["generated"]
    return kept, rejected, stats


def dedup(kept):
    """Bỏ lượt PASS trùng (cùng task, cùng lịch). Model hay lặp output dù temperature > 0."""
    seen, out = set(), []
    for r in kept:
        try:
            key = (r["id"], json.dumps(json.loads(r["output"]), sort_keys=True))
        except ValueError:  # output không phải JSON (vd mock): so nguyên văn
            key = (r["id"], r["output"].strip())
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def save(out, kept, rejected, stats):
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("kept", kept), ("rejected", rejected), ("dataset", dedup(kept))):
        write_jsonl(out / f"{name}.jsonl", rows)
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
    p.add_argument("--dedup", metavar="DIR",
                   help="không gọi model: đọc DIR/kept.jsonl, ghi DIR/dataset.jsonl đã khử trùng")
    a = p.parse_args()

    if a.dedup:
        d = Path(a.dedup)
        kept = [json.loads(l) for l in open(d / "kept.jsonl", encoding="utf-8")]
        rows = dedup(kept)
        write_jsonl(d / "dataset.jsonl", rows)
        print(f"{len(kept)} lượt PASS -> {len(rows)} lịch khác nhau, ghi {d}/dataset.jsonl")
        return

    violations = None
    if a.mock:
        reset, ask_model, verify = mock_parts()
    else:
        from env import DEFAULT_MODEL, call_model, reset
        from verifier import verify, violations

        model = a.model or DEFAULT_MODEL

        def ask_model(prompt, seed):
            return call_model(prompt, model=model, seed=seed, temperature=a.temperature)

    kept, rejected, stats = run(a.n, a.k, a.seed, reset, ask_model, verify, violations)
    if not a.mock:
        stats.update(model=model, temperature=a.temperature)
    save(Path(a.out), kept, rejected, stats)

    print(f"| Sinh | Giữ (PASS) | Giữ sau khử trùng | Loại (FAIL) | Pass rate | Task có cả PASS lẫn FAIL |")
    print(f"|---|---|---|---|---|---|")
    print(f"| {stats['generated']} | {stats['kept']} | {stats['dataset_unique']} | {stats['rejected']} | "
          f"{stats['pass_rate']:.1%} | {stats['tasks_with_pass_and_fail']}/{stats['tasks']} |")
    print("\nLý do loại:")
    for reason, c in stats["reject_reasons"].items():
        print(f"- {reason}: {c}")
    if stats["all_violations"]:
        print("\nMọi vi phạm (một output có thể nhiều mã):")
        for code, c in stats["all_violations"].items():
            print(f"- {code}: {c}")
    print(f"\nĐã ghi {a.out}/kept.jsonl, rejected.jsonl, dataset.jsonl, stats.json")


if __name__ == "__main__":
    main()
