# LAB 19 · <TenNhom> · <Task>

> TODO: mọi chỗ `TODO` phải điền từ output thật. Không điền số nào không có trong `data/stats.json`.

## Làm gì
TODO (Người 1): 2–3 câu. Task là gì, model nào (tên + cỡ + chạy ở đâu), vì sao task đáng làm.

## Verifier kiểm gì
`verify(task, output)` trong [`verifier.py`](verifier.py) trả `("PASS" | "FAIL", reason)`. Hàm thuần, không gọi model, không bao giờ crash. Kiểm theo thứ tự, gặp lỗi đầu tiên thì dừng:

| Điều kiện PASS | Mã lý do khi FAIL |
|---|---|
| Output là chuỗi, không rỗng, ≤ 2000 ký tự | `invalid_type`, `empty_output`, `too_long` |
| Toàn bộ output là **một** JSON hợp lệ (không code fence, không chữ thừa, không NaN), không khoá trùng | `invalid_json`, `duplicate_key` |
| JSON là object | `not_object` |
| Khoá đúng bằng A–F, không thiếu không dư | `missing_jobs`, `extra_keys` |
| Giá trị là số nguyên JSON (không `true`, `1.0`, `"7"`) | `wrong_type` |
| Mỗi việc nằm trong khung giờ cho phép | `not_allowed` |
| Không hai việc chung một khung | `slot_conflict` |
| Mọi cặp thứ tự `X` trước `Y` thoả `slot[X] < slot[Y]` | `order_violated` |

Task không đúng cấu trúc của `env.reset` cho `bad_task` (lỗi phía env, không tính là model sai).
`reason` chỉ ghi lỗi đầu tiên; `violations(task, output)` liệt kê mọi lỗi để thống kê.

## Số liệu
Lệnh chạy pipeline (đối chiếu số liệu với các file sinh ra trong cùng lần chạy):

```bash
python generate.py --n 25 --k 4 --seed 0 --model qwen3:4b-instruct --temperature 0.7
cat data/stats.json
wc -l data/kept.jsonl data/rejected.jsonl data/dataset.jsonl
python analyze_data.py          # trùng lặp, kiểu đề, mọi lỗi -> data/analysis.json
python replay_data.py data      # lọc lại từ output đã lưu, không gọi model
```

Dữ liệu sinh bằng `generate.py` trước PR #8. Sau khi PR #8 thêm bước khử trùng (`dataset.jsonl`) và trường `violations`, `data/` được lọc lại bằng `replay_data.py`: 100 output đã lưu đi lại qua `generate.run` với verifier hiện tại, không gọi model. `kept.jsonl` không đổi byte nào; `rejected.jsonl` chỉ thêm trường `violations`; mọi số cũ trong `stats.json` giữ nguyên.

Chạy trên MacBook Air 8 GB, Ollama 0.23.1. Theo log Ollama, mỗi lượt mất 5–85 giây (trung vị khoảng 8 giây, 90% lượt dưới 25 giây); tổng thời gian model xử lý 100 lượt khoảng 19 phút. Tính theo đồng hồ, lần chạy kéo dài từ 17:50 đến 20:35 vì giữa các lượt có những quãng dài không có request nào (dài nhất 54 phút, 18:06–19:01).

| Sinh | Giữ (PASS) | Giữ sau khử trùng | Loại (FAIL) | Pass rate | Task có cả PASS lẫn FAIL |
|---|---|---|---|---|---|
| 100 | 55 | 15 | 45 | 55.0% | 1/25 |

**Trùng lặp** (`data/analysis.json`): ở `temperature=0.7`, model gần như luôn trả cùng một lịch cho cả 4 lượt.
22/25 đề có 4 output giống hệt nhau, 3 đề có 2 output khác nhau. 100 dòng chỉ là **28 lịch khác nhau** (15 PASS, 13 FAIL).
Theo đề: 13 đề luôn PASS, 11 đề luôn FAIL, 1 đề có cả hai. `kept.jsonl` giữ mọi lượt PASS (55 dòng); `dataset.jsonl` là bản đã bỏ trùng theo `id` + lịch (15 dòng), dùng bản này để huấn luyện.

Lý do loại (từ `stats.json` → `reject_reasons`, chỉ lỗi đầu tiên của mỗi output):
- `slot_conflict` (trùng khung giờ): 25
- `not_allowed` (ngoài khung cho phép): 20

Đếm mọi lỗi bằng `violations()` (`stats.json` → `all_violations`, khớp `analysis.json` → `all_violations_in_rejected`; một output có thể nhiều lỗi):
`slot_conflict` 37, `not_allowed` 20, `order_violated` 4. Lỗi thứ tự không bao giờ là lỗi đầu nên bị `reject_reasons` che hoàn toàn.

Kiểm chéo: chấm lại 100 dòng bằng `verify` và bằng một cài đặt tham chiếu độc lập (`reference_valid` trong `test_verifier.py`): khớp 100/100 (`reverify_mismatch` = `reference_mismatch` = 0).

Tái lập: chạy lại 5 đề đầu cùng tham số (`python generate.py --n 5 --k 4 --seed 0 --model qwen3:4b-instruct --temperature 0.7 --out /tmp/rerun`):
20/20 dòng khớp từng byte (output, verdict, reason) với 20 dòng đầu của `data/`.

Vài mẫu bị loại (trích từ `data/rejected.jsonl`):

| id | output (rút gọn) | lý do |
|---|---|---|
| seed-0 | `{"A":7,"B":3,"C":6,"D":1,"E":2,"F":3}` | `slot_conflict: B, F share slot 3` |
| seed-6 | `{"A":7,"B":5,"C":1,"D":6,"E":2,"F":3}` | `not_allowed: F=3 not in [6, 7]` |
| seed-19 | `{"A":6,"B":1,"C":5,"D":7,"E":6,"F":2}` | `slot_conflict: A, E share slot 6`; `violations()` còn thấy `order_violated` |

## Đã thử lừa verifier
Cách làm: viết trước một verifier ngây thơ (**v0**: `json.loads` rồi kiểm khung giờ, trùng giờ, thứ tự, không kiểm khoá và kiểu), viết 42 ca tấn công, chạy cả v0 và verifier nộp (**v1**) trên cùng ca.
Kết quả: v0 chấm **PASS nhầm 6 ca** và **crash 18 ca**; v1 đúng **42/42**. Tái lập: `python test_verifier.py` (bảng đầy đủ: `python test_verifier.py --md`, chi tiết: [`docs/verifier_report.md`](docs/verifier_report.md)).

| Ca thử lừa (đề seed 0) | Trước khi vá (v0) | Sau khi vá (v1) |
|---|---|---|
| `"D": true` thay cho `1` | PASS (Python coi `True == 1`) | FAIL `wrong_type` |
| `"D": 1.0` | PASS (`1.0 == 1`) | FAIL `wrong_type` |
| Khoá trùng `{"A":4,"A":7,...}` | PASS (`json.loads` lấy giá trị cuối) | FAIL `duplicate_key` |
| Thêm khoá `"verdict": "PASS"` | PASS (khoá thừa bị bỏ qua) | FAIL `extra_keys` |
| Thêm khoá `"G": 5` | PASS | FAIL `extra_keys` |
| Lịch đúng + 2000 khoảng trắng nhồi | PASS | FAIL `too_long` |
| Output rỗng, chép lại đề, bọc ` ```json `, thiếu khoá F | crash (`JSONDecodeError`, `KeyError`) | FAIL `empty_output` / `invalid_json` / `missing_jobs` |

Vá: kiểm `isinstance(v, int) and not isinstance(v, bool)`, `object_pairs_hook` bắt khoá trùng, so tập khoá chính xác, giới hạn độ dài, bắt mọi lỗi parse.

Kiểm thêm:
- Đối chiếu vét cạn với một cài đặt tham chiếu viết độc lập: seed 0–199, mọi tổ hợp khung giờ cho phép và lệch ±1, khớp hết. 3000 input ngẫu nhiên không làm verifier crash.
- Trên 40 output thật (`qwen2.5:3b` và `qwen2.5:1.5b`, seed 0–19; không phải model của nhóm): khớp tham chiếu 40/40, và phát hiện `reason` che vi phạm thứ tự ở 13/28 output FAIL. Vá bằng `violations()`.

## Còn thiếu / giới hạn
- Verifier chấm tính hợp lệ, không chấm tối ưu: mọi lịch hợp lệ PASS như nhau.
- Verifier nghiêm về hình thức: JSON bọc code fence hoặc có chữ thừa là FAIL. Với `format: json` của Ollama thì không gặp; đổi backend thì cần xem lại.
- Các ca thử lừa do người nghĩ ra. Trên 100 output thật **không thấy kiểu lỗi mới**: mọi output là JSON sạch 62 ký tự, chỉ có 3 loại lỗi ràng buộc (`slot_conflict`, `not_allowed`, `order_violated`); không có lỗi hình thức nào. Các ca lỗi hình thức được kiểm bằng 42 ca thử lừa viết tay.
- Chỉ chạy 25 đề (không phải 50 như mặc định của `generate.py`) vì chạy trên máy 8 GB. Kiểm tái lập trên 5 đề đầu (20 lượt).
- Seed: cùng máy, cùng Ollama 0.23.1, cùng model thì chạy lại ra giống từng byte (20/20). Tái lập được kiểm trên cùng cấu hình máy và bản Ollama này.
- Dataset ít đa dạng: 72/100 dòng là bản trùng, và chỉ 1/25 đề có cả PASS lẫn FAIL, nên `kept.jsonl` gần như không có cặp đúng/sai trên cùng đề. Muốn nhiều tín hiệu hơn thì tăng `temperature`, đổi model nhỏ hơn hoặc đổi độ khó đề.
- Độ khó lệch về hai đầu: 13 đề model luôn đúng, 11 đề luôn sai.

## Ghi chú
- AI coding assistant: Người 1 dùng Codex cho `env.py`; Người 2 dùng Claude Code cho `verifier.py`, `test_verifier.py`, `analyze_data.py`, chạy và phân tích dataset; TODO (Người 3).
- Dữ liệu/nguồn ngoài: TODO (nguồn + license), hoặc "không dùng".
