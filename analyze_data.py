"""Phân tích dataset đã sinh: trùng lặp, kiểu đề, mọi lỗi, đối chiếu verifier.

Chạy:  python analyze_data.py            # đọc data/, ghi data/analysis.json
       python analyze_data.py --dir X    # thư mục khác

Mọi con số trong README ngoài stats.json lấy từ file analysis.json này.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from test_verifier import reference_valid
from verifier import PASS, verify, violations


def load(d: Path) -> list[dict]:
    return [json.loads(line) for name in ("kept", "rejected")
            for line in open(d / f"{name}.jsonl", encoding="utf-8")]


def canonical(output: str) -> str:
    """Hai output cùng lịch (khác khoảng trắng/thứ tự khoá) coi là một."""
    try:
        return json.dumps(json.loads(output), sort_keys=True)
    except ValueError:
        return output


def analyze(rows: list[dict]) -> dict:
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["id"]].append(r)

    unique = {}  # (id, lịch) -> verdict
    for r in rows:
        unique[(r["id"], canonical(r["output"]))] = r["verdict"]

    kinds = Counter()
    for rs in by_task.values():
        verdicts = {r["verdict"] for r in rs}
        kinds["all_pass" if verdicts == {PASS} else "all_fail" if PASS not in verdicts else "mixed"] += 1

    distinct_per_task = Counter(len({canonical(r["output"]) for r in rs}) for rs in by_task.values())

    failed = [r for r in rows if r["verdict"] != PASS]
    all_violations = Counter(code for r in failed for code in violations(r, r["output"]))

    reverify_mismatch = sum(verify(r, r["output"])[0] != r["verdict"] for r in rows)
    reference_mismatch = 0
    for r in rows:
        try:
            ref = PASS if reference_valid(r["answer"], json.loads(r["output"])) else "FAIL"
        except (ValueError, TypeError, KeyError):
            ref = "FAIL"
        reference_mismatch += ref != r["verdict"]

    return {
        "rows": len(rows),
        "tasks": len(by_task),
        "unique_outputs": len(unique),
        "unique_pass": sum(v == PASS for v in unique.values()),
        "unique_fail": sum(v != PASS for v in unique.values()),
        "duplicate_rows": len(rows) - len(unique),
        "tasks_by_distinct_outputs": {str(k): v for k, v in sorted(distinct_per_task.items())},
        "tasks_all_pass": kinds["all_pass"],
        "tasks_all_fail": kinds["all_fail"],
        "tasks_mixed": kinds["mixed"],
        "all_violations_in_rejected": dict(all_violations.most_common()),
        "reverify_mismatch": reverify_mismatch,
        "reference_mismatch": reference_mismatch,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", default="data")
    a = p.parse_args()
    d = Path(a.dir)
    result = analyze(load(d))
    (d / "analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
