# LAB 19 · Mixue · Xếp lịch ca Mixue

## Làm gì

Nhóm xây dựng bài toán xếp 6 công việc vào 7 khung giờ trong một ca tại quán Mixue. Model `qwen3:4b-instruct` (4 tỷ tham số) chạy cục bộ qua Ollama và trả lịch dạng JSON. Bài toán phù hợp để tạo dataset vì code có thể kiểm toàn bộ ràng buộc.

## Verifier và ca thử lừa

`verify(task, output)` yêu cầu một JSON object thuần, tối đa 2000 ký tự, có đúng các mã A–F và mỗi mã xuất hiện một lần. Giá trị phải là số nguyên, nằm trong khung giờ cho phép, không trùng giờ và thỏa thứ tự bắt buộc. `reason` ghi lỗi đầu tiên, còn `violations()` liệt kê mọi lỗi.

Nhóm thử 42 ca. Verifier ban đầu cho PASS nhầm 6 ca và crash 18 ca. Bản cuối đúng 42/42 sau khi kiểm kiểu, khóa trùng và khóa thừa. Ví dụ, `"D": true` từng PASS do Python coi `True == 1`, nay bị loại với `wrong_type`. Chạy `python test_verifier.py` để kiểm lại. [Báo cáo verifier](docs/verifier_report.md)

## Dataset và cách kiểm lại

| Lượt sinh | PASS | FAIL | PASS sau khử trùng | Đề có cả PASS và FAIL |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 55 (55%) | 45 | 15 | 1/25 |

```bash
python generate.py --n 25 --k 4 --seed 0 --model qwen3:4b-instruct --temperature 0.7 --out data_rerun
python replay_data.py data
```

Lệnh thứ hai chấm và lọc lại 100 output đã lưu mà không gọi model. Cả 100 verdict khớp với cài đặt tham chiếu. Lý do loại đầu tiên là trùng giờ ở 25 lượt và sai khung cho phép ở 20 lượt. Khi đếm mọi lỗi, verifier còn ghi nhận 4 lượt vi phạm thứ tự. [Số liệu](data/stats.json) · [Phân tích](data/analysis.json)

| Mẫu bị loại | Lý do |
| --- | --- |
| `seed-0` với `"B":3,"F":3` | B và F trùng khung 3 |
| `seed-6` với `"F":3` | F chỉ được làm ở khung 6 hoặc 7 |

## Giới hạn

Verifier chấm tính hợp lệ của lịch. Dataset ít đa dạng, với 28 lịch khác nhau trong 100 lượt. Nhóm đã kiểm tra tính tái lập trên 5 đề đầu cùng máy và phiên bản Ollama 0.23.1. Cả 20 lượt khớp từng byte.

Mọi đề được sinh bằng `env.reset(seed)`. Người 1 dùng Codex cho environment. Người 2 và 3 dùng Claude Code. [Đóng góp từng thành viên](TEAM.md)
