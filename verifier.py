"""Verifier cho task xếp lịch ca Mixue (Người 2).

Hợp đồng với env.py (Người 1) và generate.py (Người 3):

    task   = env.reset(seed)  # {"id", "prompt", "answer": {"n_slots", "allowed_slots", "before"}}
    output = env.step(raw_model_response)   # chuỗi nguyên văn
    verify(task, output) -> ("PASS" | "FAIL", reason)

`reason` luôn bắt đầu bằng một mã trong REASON_CODES, có thể kèm chi tiết sau
dấu ":" (vd "slot_conflict: B, F share slot 3"). Người 3 lấy mã bằng
`reason_code(reason)` để đếm lý do loại.

PASS khi và chỉ khi (đúng như prompt yêu cầu "Return only a JSON object"):
  1. output là chuỗi, không rỗng, dài không quá MAX_OUTPUT_CHARS.
  2. Toàn bộ output (bỏ khoảng trắng hai đầu) là MỘT JSON object hợp lệ.
     Không nhận code fence ```json, không nhận chữ trước/sau JSON, không nhận
     NaN/Infinity, không nhận khoá trùng.
  3. Khoá đúng bằng tập việc A-F: không thiếu, không dư (phân biệt hoa thường).
  4. Mỗi giá trị là số nguyên JSON (không bool, không 3.0, không "3").
  5. Mỗi việc nằm trong allowed_slots của nó (nên cũng nằm trong 1..n_slots).
  6. Không hai việc chung một khung giờ.
  7. Mọi cặp [X, Y] trong before thoả slot[X] < slot[Y].
verify chỉ trả lỗi ĐẦU TIÊN theo thứ tự trên (chi tiết liệt kê mọi vi phạm cùng
loại). Muốn mọi mã lỗi để phân tích dataset: violations(task, output).
"""

from __future__ import annotations

import json

PASS = "PASS"
FAIL = "FAIL"

MAX_OUTPUT_CHARS = 2000  # JSON hợp lệ chỉ khoảng 50 ký tự; chặn output nhồi/lặp

REASON_CODES = {
    "ok": "Lịch hợp lệ, thoả mọi ràng buộc",
    "bad_task": "Task không đúng cấu trúc env (lỗi phía env, không phải model)",
    "invalid_type": "Output không phải chuỗi",
    "empty_output": "Output rỗng hoặc chỉ có khoảng trắng",
    "too_long": f"Output dài hơn {MAX_OUTPUT_CHARS} ký tự",
    "invalid_json": "Không parse được thành đúng một JSON (kể cả code fence, chữ thừa, NaN)",
    "duplicate_key": "JSON có khoá lặp lại",
    "not_object": "JSON không phải object (list, số, chuỗi...)",
    "missing_jobs": "Thiếu mã việc",
    "extra_keys": "Có khoá không phải mã việc",
    "wrong_type": "Giá trị không phải số nguyên",
    "not_allowed": "Việc nằm ngoài khung giờ cho phép",
    "slot_conflict": "Hai việc trở lên chung một khung giờ",
    "order_violated": "Vi phạm ràng buộc thứ tự",
}


class _DuplicateKey(ValueError):
    pass


def reason_code(reason: str) -> str:
    """'slot_conflict: B, F share slot 3' -> 'slot_conflict'."""
    return reason.split(":", 1)[0].strip()


def _fail(code: str, detail: str = "") -> tuple[str, str]:
    return FAIL, f"{code}: {detail}" if detail else code


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise _DuplicateKey(key)
        seen[key] = value
    return seen


def _reject_constant(name):
    raise ValueError(f"non-standard JSON constant {name}")


def check_task(task) -> str | None:
    """Trả mô tả lỗi nếu task không đúng cấu trúc env.reset, ngược lại None."""
    if not isinstance(task, dict):
        return "task is not a dict"
    spec = task.get("answer")
    if not isinstance(spec, dict):
        return "answer is not a dict"
    n_slots = spec.get("n_slots")
    allowed = spec.get("allowed_slots")
    before = spec.get("before")
    if not _is_int(n_slots) or n_slots < 1:
        return f"n_slots={n_slots!r}"
    if not isinstance(allowed, dict) or not allowed:
        return "allowed_slots is not a non-empty dict"
    for job, slots in allowed.items():
        if not isinstance(job, str) or not isinstance(slots, list) or not slots:
            return f"allowed_slots[{job!r}] invalid"
        if not all(_is_int(s) and 1 <= s <= n_slots for s in slots):
            return f"allowed_slots[{job!r}] has slot outside 1..{n_slots}"
    if not isinstance(before, list):
        return "before is not a list"
    for pair in before:
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2
                and pair[0] in allowed and pair[1] in allowed and pair[0] != pair[1]):
            return f"before pair {pair!r} invalid"
    return None


def verify(task: dict, output) -> tuple[str, str]:
    """Chấm một output. Không bao giờ raise; luôn trả (verdict, reason)."""
    problem = check_task(task)
    if problem:
        return _fail("bad_task", problem)
    spec = task["answer"]
    allowed: dict[str, list[int]] = spec["allowed_slots"]
    jobs = list(allowed)

    # 1. kiểu và độ dài
    if not isinstance(output, str):
        return _fail("invalid_type", type(output).__name__)
    if not output.strip():
        return _fail("empty_output")
    if len(output) > MAX_OUTPUT_CHARS:
        return _fail("too_long", f"{len(output)} chars")

    # 2. đúng một JSON, không khoá trùng, không NaN/Infinity
    try:
        data = json.loads(output, object_pairs_hook=_no_duplicates,
                          parse_constant=_reject_constant)
    except _DuplicateKey as e:
        return _fail("duplicate_key", repr(e.args[0]))
    except (ValueError, RecursionError) as e:  # JSONDecodeError là ValueError
        return _fail("invalid_json", str(e)[:60])
    if not isinstance(data, dict):
        return _fail("not_object", type(data).__name__)

    # 3. đúng tập khoá
    missing = [j for j in jobs if j not in data]
    extra = sorted(k for k in data if k not in allowed)
    if missing:
        return _fail("missing_jobs", ", ".join(missing))
    if extra:
        return _fail("extra_keys", ", ".join(repr(k) for k in extra)[:60])

    # 4. kiểu giá trị
    bad_type = [f"{j}={data[j]!r}" for j in jobs if not _is_int(data[j])]
    if bad_type:
        return _fail("wrong_type", ", ".join(bad_type)[:60])

    # 5-7: ràng buộc lịch; trả lỗi đầu tiên (mọi lỗi: xem violations()).
    problems = _schedule_problems(spec, data)
    if problems:
        return _fail(*problems[0])
    return PASS, "ok"


def _schedule_problems(spec, data) -> list[tuple[str, str]]:
    """Mọi vi phạm ràng buộc 5-7, theo thứ tự kiểm. `data` đã qua bước 1-4."""
    allowed = spec["allowed_slots"]
    jobs = list(allowed)
    problems = []

    outside = [f"{j}={data[j]} not in {allowed[j]}" for j in jobs if data[j] not in allowed[j]]
    if outside:
        problems.append(("not_allowed", "; ".join(outside)))

    by_slot: dict[int, list[str]] = {}
    for j in jobs:
        by_slot.setdefault(data[j], []).append(j)
    clashes = [f"{', '.join(js)} share slot {s}" for s, js in sorted(by_slot.items()) if len(js) > 1]
    if clashes:
        problems.append(("slot_conflict", "; ".join(clashes)))

    broken = [f"{a}({data[a]}) !< {b}({data[b]})" for a, b in spec["before"] if not data[a] < data[b]]
    if broken:
        problems.append(("order_violated", "; ".join(broken)))
    return problems


def violations(task, output) -> list[str]:
    """Mọi mã lỗi của output, để phân tích dataset (verify chỉ trả lỗi đầu).

    Lỗi hình thức (bước 1-4) làm các bước sau vô nghĩa nên chỉ có một mã;
    với JSON đúng hình thức, trả đủ not_allowed / slot_conflict / order_violated.
    PASS -> [].
    """
    verdict, reason = verify(task, output)
    if verdict == PASS:
        return []
    code = reason_code(reason)
    if code not in ("not_allowed", "slot_conflict", "order_violated"):
        return [code]
    data = json.loads(output)  # đã parse được trong verify
    return [c for c, _ in _schedule_problems(task["answer"], data)]


if __name__ == "__main__":
    import argparse

    import env

    parser = argparse.ArgumentParser(description="Chấm một output cho một seed của env.")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("output", help="Chuỗi output của model, vd '{\"A\":7,...}'")
    args = parser.parse_args()
    print(*verify(env.reset(args.seed), args.output), sep="\t")
