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
python generate.py --n TODO --k 4 --seed TODO --temperature 0.7
cat data/stats.json
wc -l data/kept.jsonl data/rejected.jsonl
```

| Sinh | Giữ (PASS) | Loại (FAIL) | Pass rate | Task có cả PASS lẫn FAIL |
|---|---|---|---|---|
| TODO | TODO | TODO | TODO | TODO |

Lý do loại (từ `stats.json` → `reject_reasons`):
- TODO

Vài mẫu bị loại (trích từ `data/rejected.jsonl`):

| id | output (rút gọn) | lý do |
|---|---|---|
| TODO | TODO | TODO |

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
- Các ca thử lừa do người nghĩ ra; TODO (Người 2, sau khi có dataset): ghi kiểu lỗi mới thấy trong `data/rejected.jsonl`, hoặc "không thấy kiểu lỗi mới".
- TODO: phần nào chưa chạy, ghi đúng tình trạng.
- Model có seed hay không: nếu model không tôn trọng seed (API, sampling) thì chạy lại có thể ra số khác. Ghi rõ ở đây.
- TODO: verifier còn bỏ sót loại lỗi nào; dataset lệch về kiểu task nào.

## Ghi chú
- AI coding assistant: TODO (công cụ nào, dùng cho phần nào).
- Dữ liệu/nguồn ngoài: TODO (nguồn + license), hoặc "không dùng".
