# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): Mixue
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): [K5-L3B-Track3-DAY19-Mixue-SyntheticDatasetLab](https://github.com/Ama2352/K5-L3B-Track3-DAY19-Mixue-SyntheticDatasetLab)
- Task nhóm chọn: Xếp lịch 6 công việc trong 7 khung giờ cho một ca tại quán Mixue, theo khung giờ cho phép và ràng buộc thứ tự.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Hồ Nguyễn Minh Sang | 2A202603905 | Environment |
|   2 | Nguyễn Thảo Quyên | 2A202603895 | Verifier |
|   3 | Vũ Ngọc Quỳnh Anh | 2A202603875 | Dataset và README |

## Giao diện xếp lịch ca Mixue

Một ca có 7 khung giờ và 6 việc A–F. Mỗi việc chiếm một khung giờ. Mỗi đề có ít nhất một lịch hợp lệ. Các mã việc và khung giờ được mô tả trong prompt tiếng Anh để chạy với model local.

- `env.reset(seed)` trả `{"id": "seed-0", "prompt": "...", "answer": {...}}`. Cùng seed cho cùng đề. `answer.n_slots` là số khung giờ, `answer.allowed_slots` ánh xạ mã việc sang danh sách giờ cho phép và mỗi cặp `[A, B]` trong `answer.before` yêu cầu `slot[A] < slot[B]`.
- `env.call_model(task["prompt"], seed=seed)` gửi prompt đến Ollama local, mặc định dùng `qwen3:4b-instruct`. `env.step(output)` chuyển nguyên văn chuỗi phản hồi sang `verify(task, output)`. Khi tích hợp pipeline, chuyển riêng `task["prompt"]` vào model.
- Verifier chấp nhận mọi JSON object có đúng một giá trị cho từng mã A–F. Giá trị phải là số nguyên trong các khung giờ cho phép, các việc phải dùng khung giờ khác nhau và mọi cặp thứ tự phải thỏa. Output rỗng, JSON lỗi, khóa trùng, thiếu hoặc dư mã việc và giá trị boolean đều FAIL. Trả kèm lý do.
- Mỗi dòng trong `kept.jsonl` và `rejected.jsonl` dùng các trường `id`, `prompt`, `output`, `verdict`, `reason`. `output` là chuỗi nguyên văn và `verdict` là `"PASS"` hoặc `"FAIL"`.

Với đề `python env.py --seed 0`:

| Kết quả | Output | Lý do |
| --- | --- | --- |
| PASS | `{"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}` | Đủ 6 việc và thỏa mọi ràng buộc |
| FAIL | `{"A":7,"B":3,"C":6,"D":1,"E":2,"F":3}` | B và F cùng khung 3 |

Chạy `python -m unittest discover -v` để kiểm tra giao diện và tính tái lập. Chạy `python env.py --seed 0 --model qwen3:4b-instruct` để lấy một phản hồi thật khi Ollama đang chạy và đã có model.

Bằng chứng environment ở commit `1d84184`. Chạy thử trên Ollama với `qwen3:4b-instruct`, một lượt mỗi seed từ 0 đến 19, nhiệt độ 0. Chấm sơ bộ theo các ràng buộc ở trên cho kết quả 12/20 PASS (60%), 4 lượt sai khung giờ cho phép và 4 lượt trùng khung giờ. Đây là số chạy thử của environment. Khi ghép verifier của Người 2, nhóm cần đo lại cho dataset nộp.

Người 1 dùng Codex để triển khai và kiểm thử `env.py`.


## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## HoVaTen-MSSV

### Phần việc phụ trách

Phần 1 (environment, verifier) hay phần 2 (sinh, chấm, lọc), và file nào.

### Đóng góp cụ thể

Task làm gì và verifier kiểm điều kiện nào. Ca đã thử lừa: verifier chấm gì, vá thế nào nếu lách được. Nếu phụ trách dataset: sinh bao nhiêu, giữ bao nhiêu, vì sao loại. Nếu dùng AI coding assistant, ghi một dòng ở đây và trong README.

### Bằng chứng

Đường dẫn file hoặc mã commit. Một lệnh hoặc một lần chạy người khác tính lại được (số sinh, số giữ, số loại). Phần chưa chạy: ghi đúng tình trạng trong mục này và trong README.
