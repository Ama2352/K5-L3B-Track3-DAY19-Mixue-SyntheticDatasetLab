# LAB 19 · Dataset từ environment của bạn

> **README nộp bài của nhóm Mixue: [README_NHOM.md](README_NHOM.md)** · Thành viên và đóng góp: [TEAM.md](TEAM.md)

**Dựng một environment nhỏ có verifier, rồi dùng nó để sinh và lọc một dataset của riêng bạn.**

Đề tài, công cụ, model, ngôn ngữ, cách làm: bạn chọn. Không có starter pack, không có bước bắt buộc.
Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

![Task, environment, model, verifier, dataset; thử lừa verifier trước](assets/lab19-loop.svg)

## Hai phần

1. **Environment.** Một chỗ để model làm việc, và code biết thế nào là đúng.
   Tự hỏi: code chấm được không? Model có lúc đúng lúc sai không? Lừa được verifier không?
2. **Dataset.** Cho model chạy trong đó nhiều lần, giữ những gì verifier chấp nhận.

![Nhiều lượt chạy qua verifier; giữ một phần, phần bị loại có lý do](assets/lab19-funnel.svg)

### Vì sao chọn độ khó ở giữa

Task mà model luôn đúng hoặc luôn sai cho cùng một kết quả ở mọi lượt, nên verifier không phân biệt được gì.
Hình dưới tính tỉ lệ task có cả PASS lẫn FAIL theo pass rate *p* và số lượt *k*: `1 − pᵏ − (1 − p)ᵏ`.

![Tỉ lệ task có cả PASS lẫn FAIL theo pass rate và số lượt](assets/lab19-passrate.svg)

## Nộp ba thứ, kể cả những gì không chạy

![Ba thứ cần nộp: code, dataset, README](assets/lab19-deliverables.svg)

Miễn phí, máy chấm được, đo trung thực. Không cộng điểm cho dataset lớn. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Guide tương tác

Mở [`guide/index.html`](guide/index.html) trong trình duyệt (chạy offline): định hướng hai phần, vài trang
"hiểu thêm" có tương tác, công cụ, cách nộp, **24 tài liệu đọc thêm** và hỏi đáp.

[![Guide tương tác LAB 19](assets/guide-preview.png)](guide/index.html)

Người 1 dùng Codex để triển khai và kiểm thử environment. Giao diện tích hợp và ví dụ PASS/FAIL nằm trong [TEAM.md](TEAM.md#giao-diện-xếp-lịch-ca-mixue).

Pilot kiểm tra độ khó dùng `qwen3:4b-instruct` trên Ollama, nhiệt độ 0, một lượt cho mỗi đề có seed từ 0 đến 19. Chấm bằng `verifier.py` tại commit `6463b71` được **12/20 PASS (60%)** và **8/20 FAIL**. Lỗi đầu tiên là trùng khung giờ ở 5 lượt và dùng khung giờ ngoài danh sách ở 3 lượt. Số liệu dataset nộp xem [README_NHOM.md](README_NHOM.md) và [data/stats.json](data/stats.json).
