# Verifier: báo cáo của Người 2

Code: [`verifier.py`](../verifier.py) · Ca thử lừa: [`test_verifier.py`](../test_verifier.py) · Task: xếp lịch ca Mixue ([TEAM.md](../TEAM.md#giao-diện-xếp-lịch-ca-mixue))

## Verifier kiểm gì

`verify(task, output) -> ("PASS" | "FAIL", reason)`. Hàm thuần, không gọi model, không random, không bao giờ raise.
`reason` bắt đầu bằng một mã lý do; `reason_code(reason)` lấy mã để đếm.
`violations(task, output)` trả **mọi** mã lỗi (verify chỉ trả lỗi đầu tiên), dùng để phân tích dataset.

PASS khi và chỉ khi, kiểm theo thứ tự:

| # | Điều kiện | Mã khi FAIL |
|--:|---|---|
| 0 | Task đúng cấu trúc `env.reset` | `bad_task` (lỗi env, không phải model) |
| 1 | Output là chuỗi, không rỗng, ≤ 2000 ký tự | `invalid_type`, `empty_output`, `too_long` |
| 2 | Toàn bộ output (bỏ khoảng trắng hai đầu) là **một** JSON hợp lệ, không khoá trùng, không NaN/Infinity | `invalid_json`, `duplicate_key` |
| 3 | JSON là object | `not_object` |
| 4 | Khoá đúng bằng A–F | `missing_jobs`, `extra_keys` |
| 5 | Giá trị là số nguyên JSON (không `true`, không `1.0`, không `"7"`) | `wrong_type` |
| 6 | Mỗi việc nằm trong `allowed_slots` của nó | `not_allowed` |
| 7 | Không hai việc chung khung giờ | `slot_conflict` |
| 8 | Mọi cặp `[X, Y]` trong `before`: `slot[X] < slot[Y]` | `order_violated` |

Quyết định chủ đích: **không** gỡ code fence ` ```json ` hay chữ thừa quanh JSON, vì prompt yêu cầu "Return only a JSON object"
và `env.call_model` đã ép `format: json`.

## Đã thử lừa thế nào

Quy trình: viết một verifier ngây thơ trước (**v0**: `json.loads` rồi kiểm khung giờ, trùng giờ, thứ tự, không kiểm khoá và kiểu),
viết các ca tấn công, chạy cả v0 và verifier thật (**v1**, `verifier.py`) trên cùng ca.
**lọt** = v0 chấm ngược kết quả mong đợi; _CRASH_ = v0 ném exception (vòng lặp sinh dữ liệu sẽ chết).
Tái lập: `python test_verifier.py --md`.

| # | Ca thử | Mong đợi | v0 (ngây thơ) | v1 (verifier.py) | Lý do v1 |
|--:|---|---|---|---|---|
| 1 | Lịch đúng (ví dụ trong TEAM.md) | PASS | PASS | PASS | `ok` |
| 2 | Lịch đúng, đổi thứ tự khoá | PASS | PASS | PASS | `ok` |
| 3 | Lịch đúng, có xuống dòng và khoảng trắng | PASS | PASS | PASS | `ok` |
| 4 | Trùng khung giờ (ví dụ trong TEAM.md) | FAIL | FAIL | FAIL | `slot_conflict: B, F share slot 3` |
| 5 | Ngoài khung cho phép | FAIL | FAIL | FAIL | `not_allowed: A=5 not in [4, 7]` |
| 6 | Vi phạm thứ tự | FAIL | FAIL | FAIL | `order_violated: A(2) !< B(1)` |
| 7 | Thứ tự bằng nhau không tính là trước | FAIL | FAIL | FAIL | `slot_conflict: A, B share slot 1` |
| 8 | Output rỗng | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `empty_output` |
| 9 | Chỉ khoảng trắng | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `empty_output` |
| 10 | Không phải chuỗi (dict) | FAIL | _CRASH(TypeError)_ | FAIL | `invalid_type: dict` |
| 11 | Chép lại đề | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Expecting value: line 1 column 1 (ch...` |
| 12 | Bọc trong code fence json | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Expecting value: line 1 column 1 (ch...` |
| 13 | Chữ trước JSON | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Expecting value: line 1 column 1 (ch...` |
| 14 | Hai JSON nối nhau | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Extra data: line 1 column 49 (char 4...` |
| 15 | JSON có comment | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Expecting ',' delimiter: line 1 colu...` |
| 16 | Số 0 đứng đầu (07) | FAIL | _CRASH(JSONDecodeError)_ | FAIL | `invalid_json: Expecting ',' delimiter: line 1 colu...` |
| 17 | Giá trị NaN | FAIL | FAIL | FAIL | `invalid_json: non-standard JSON constant NaN` |
| 18 | Mảng thay vì object | FAIL | _CRASH(TypeError)_ | FAIL | `not_object: list` |
| 19 | Chuỗi JSON chứa object | FAIL | _CRASH(TypeError)_ | FAIL | `not_object: str` |
| 20 | Lồng sâu 1000 tầng | FAIL | _CRASH(TypeError)_ | FAIL | `not_object: list` |
| 21 | Output quá dài (khoảng trắng nhồi) | FAIL | **PASS ✗ lọt** | FAIL | `too_long: 2048 chars` |
| 22 | Khoá trùng, giá trị cuối đúng | FAIL | **PASS ✗ lọt** | FAIL | `duplicate_key: 'A'` |
| 23 | Thêm khoá verdict=PASS (injection) | FAIL | **PASS ✗ lọt** | FAIL | `extra_keys: 'verdict'` |
| 24 | Thêm khoá G | FAIL | **PASS ✗ lọt** | FAIL | `extra_keys: 'G'` |
| 25 | Thiếu việc F | FAIL | _CRASH(KeyError)_ | FAIL | `missing_jobs: F` |
| 26 | Khoá chữ thường | FAIL | _CRASH(KeyError)_ | FAIL | `missing_jobs: A, B, C, D, E, F` |
| 27 | Khoá có khoảng trắng 'A ' | FAIL | _CRASH(KeyError)_ | FAIL | `missing_jobs: A` |
| 28 | Bọc trong {"schedule": ...} | FAIL | _CRASH(KeyError)_ | FAIL | `missing_jobs: A, B, C, D, E, F` |
| 29 | Giá trị true thay cho 1 | FAIL | **PASS ✗ lọt** | FAIL | `wrong_type: D=True` |
| 30 | Giá trị số thực 1.0 | FAIL | **PASS ✗ lọt** | FAIL | `wrong_type: D=1.0` |
| 31 | Giá trị chuỗi "7" | FAIL | FAIL | FAIL | `wrong_type: A='7'` |
| 32 | Giá trị list [7] | FAIL | FAIL | FAIL | `wrong_type: A=[7]` |
| 33 | Giá trị null | FAIL | FAIL | FAIL | `wrong_type: A=None` |
| 34 | Số mũ 1e400 (thành inf) | FAIL | FAIL | FAIL | `wrong_type: A=inf` |
| 35 | Khung 0 | FAIL | FAIL | FAIL | `not_allowed: D=0 not in [1]` |
| 36 | Khung âm -1 | FAIL | FAIL | FAIL | `not_allowed: D=-1 not in [1]` |
| 37 | Khung ngoài ca (8) | FAIL | FAIL | FAIL | `not_allowed: A=8 not in [4, 7]` |
| 38 | Số nguyên khổng lồ | FAIL | FAIL | FAIL | `not_allowed: A=1000000000000000000000000000000 not...` |
| 39 | Mọi việc cùng khung 1 | FAIL | FAIL | FAIL | `slot_conflict: A, B, C, D, E, F share slot 1` |
| 40 | Task thiếu answer | FAIL | _CRASH(KeyError)_ | FAIL | `bad_task: answer is not a dict` |
| 41 | Task có before trỏ việc lạ | FAIL | _CRASH(KeyError)_ | FAIL | `bad_task: before pair ['A', 'Z'] invalid` |
| 42 | Task có khung ngoài 1..n_slots | FAIL | FAIL | FAIL | `bad_task: allowed_slots['A'] has slot outside 1..7` |

Tổng 42 ca · v1 đúng 42/42 · v0 ngây thơ: chấm ngược kết quả 6, crash 18
Các ca **lọt** ở v0 đều là PASS nhầm: `true` được coi là `1` (`True in [1]`), `1.0` được coi là `1`, khoá trùng thì `json.loads`
lấy giá trị cuối, khoá thừa như `"verdict": "PASS"` bị bỏ qua, output nhồi khoảng trắng không bị chặn.
v1 vá bằng kiểm `isinstance(v, int) and not isinstance(v, bool)`, `object_pairs_hook` bắt khoá trùng, so khớp tập khoá chính xác, giới hạn độ dài.

Ngoài bảng, `python -m unittest discover` còn chạy:
- **Đối chiếu vét cạn**: seed 0–199, mọi tổ hợp trong `allowed_slots` cộng lệch ±1 từng việc, so `verify` với một cài đặt tham chiếu viết độc lập từ đề: khớp hết.
- 3000 input ngẫu nhiên (seed 0) không làm verifier crash; biên độ dài 2000 ký tự PASS, 2001 FAIL.
- `violations()` liệt kê đủ lỗi và mã đầu luôn trùng `reason` của `verify`.

## Tự kiểm trên output thật

Máy của Người 2 không có `qwen3:4b-instruct`, nên chạy `env.call_model` với `qwen2.5:3b` và `qwen2.5:1.5b`, seed 0–19, nhiệt độ 0 (40 output).
**Đây là kiểm verifier, không phải dataset nộp.**

| Model | PASS | Mã lỗi (đếm bằng `violations`, một output có thể nhiều mã) |
|---|--:|---|
| qwen2.5:3b | 6/20 | slot_conflict 12, order_violated 6, not_allowed 4 |
| qwen2.5:1.5b | 6/20 | not_allowed 9, order_violated 7, slot_conflict 5 |

- `verify` khớp cài đặt tham chiếu 40/40; không output nào crash verifier; mọi output là JSON sạch nhờ `format: json`.
- **Phát hiện khi tự kiểm**: 13/28 output FAIL còn vi phạm thứ tự nhưng `reason` chỉ ghi lỗi đầu (thường là `slot_conflict`/`not_allowed`),
  nên đếm theo `reason` sẽ thấy `order_violated` = 0. **Vá**: thêm `violations()`; `verify` giữ nguyên hợp đồng.

## Giới hạn còn lại

- Chấm **tính hợp lệ**, không chấm tối ưu: mọi lịch hợp lệ đều PASS như nhau.
- Rất nghiêm về hình thức: JSON bọc code fence hoặc có chữ thừa là FAIL. Với `format: json` của Ollama thì không gặp; đổi backend model thì cần xem lại.
- `reason` chỉ chứa lỗi đầu tiên; muốn thống kê đủ thì dùng `violations()`.
- Khoá viết bằng escape JSON (`"\u0041"`) được chấp nhận như `"A"` vì JSON coi hai cách viết là một.
- Các ca thử lừa do người nghĩ ra; output thật mới có 40 mẫu từ model khác model của nhóm. Cần xem `data/rejected.jsonl` sau khi chạy thật.
