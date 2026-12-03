# LAB 19 · <TenNhom> · <Task>

> TODO: mọi chỗ `TODO` phải điền từ output thật. Không điền số nào không có trong `data/stats.json`.

## Làm gì
TODO (Người 1): 2–3 câu. Task là gì, model nào (tên + cỡ + chạy ở đâu), vì sao task đáng làm.

## Verifier kiểm gì
TODO (Người 2): liệt kê điều kiện PASS, mỗi điều kiện một dòng, kèm lý do FAIL tương ứng.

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
TODO (Người 2): mỗi ca một dòng: output lừa → verifier chấm gì lúc đầu → đã vá thế nào → chấm lại ra sao.

| Ca thử lừa | Trước khi vá | Sau khi vá |
|---|---|---|
| TODO | TODO | TODO |

## Còn thiếu / giới hạn
- TODO: phần nào chưa chạy, ghi đúng tình trạng.
- Model có seed hay không: nếu model không tôn trọng seed (API, sampling) thì chạy lại có thể ra số khác. Ghi rõ ở đây.
- TODO: verifier còn bỏ sót loại lỗi nào; dataset lệch về kiểu task nào.

## Ghi chú
- AI coding assistant: TODO (công cụ nào, dùng cho phần nào).
- Dữ liệu/nguồn ngoài: TODO (nguồn + license), hoặc "không dùng".
