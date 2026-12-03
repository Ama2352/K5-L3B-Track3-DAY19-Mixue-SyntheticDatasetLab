"""Lọc lại một thư mục dataset bằng generate.run hiện tại, không gọi model.

Đọc output nguyên văn đã lưu trong DIR/kept.jsonl + rejected.jsonl, đưa lại qua
verify / violations / dedup của generate.py, ghi đè DIR (kept, rejected,
dataset, stats). Dùng khi đổi bước chấm/lọc mà không muốn sinh lại.

Chạy:  python replay_data.py data
"""

import json
import sys
from pathlib import Path

import generate
from env import reset
from verifier import violations, verify


def main(d: Path):
    old = json.loads((d / "stats.json").read_text(encoding="utf-8"))
    rows = [json.loads(line) for name in ("kept", "rejected")
            for line in open(d / f"{name}.jsonl", encoding="utf-8")]
    stored = {(r["id"], r["attempt"]): r["output"] for r in rows}
    assert len(stored) == len(rows) == old["generated"], "thiếu hoặc trùng lượt"

    def ask_model(prompt, seed):  # thay call_model: trả output đã lưu của lượt đó
        i, j = divmod(seed - old["seed"] * 100_000, 1000)
        return stored[(f"seed-{old['seed'] + i}", j)]

    kept, rejected, stats = generate.run(old["tasks"], old["attempts_per_task"], old["seed"],
                                         reset, ask_model, verify, violations)
    stats.update(model=old["model"], temperature=old["temperature"])
    generate.save(d, kept, rejected, stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data"))
