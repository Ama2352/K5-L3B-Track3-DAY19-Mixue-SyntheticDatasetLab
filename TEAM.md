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
- `env.call_model(task["prompt"], seed=seed)` gửi prompt đến Ollama local với `format: "json"`, mặc định dùng `qwen3:4b-instruct`. `env.step(output)` chuyển nguyên văn chuỗi phản hồi sang `verify(task, output)`. Khi tích hợp pipeline, chuyển riêng `task["prompt"]` vào model. Nếu đổi backend, báo người phụ trách verifier và kiểm tra một phản hồi thật qua verifier trước khi chạy dataset.
- Verifier yêu cầu một JSON object thuần, có đúng một giá trị cho từng mã A–F. Giá trị phải là số nguyên trong các khung giờ cho phép, các việc phải dùng khung giờ khác nhau và mọi cặp thứ tự phải thỏa. Output bọc trong code fence, có chữ thừa ngoài JSON, rỗng, JSON lỗi, khóa trùng, thiếu hoặc dư mã việc và giá trị boolean đều FAIL. Trả kèm lý do.
- Mỗi dòng trong `kept.jsonl` và `rejected.jsonl` dùng các trường `id`, `prompt`, `output`, `verdict`, `reason`. `output` là chuỗi nguyên văn và `verdict` là `"PASS"` hoặc `"FAIL"`.

Với đề `python env.py --seed 0`:

| Kết quả | Output | Lý do |
| --- | --- | --- |
| PASS | `{"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}` | Đủ 6 việc và thỏa mọi ràng buộc |
| FAIL | `{"A":7,"B":3,"C":6,"D":1,"E":2,"F":3}` | B và F cùng khung 3 |

Chạy `python -m unittest discover -v` để kiểm tra giao diện và tính tái lập. Chạy `python env.py --seed 0 --model qwen3:4b-instruct` để lấy một phản hồi thật khi Ollama đang chạy và đã có model.

Để đo tỉ lệ đề có cả PASS lẫn FAIL, giữ nguyên đề và chạy 4 lượt ở `temperature=0.7` với seed model lần lượt là 0, 1, 2 và 3. Ví dụ lượt đầu: `python env.py --seed 0 --model qwen3:4b-instruct --model-seed 0 --temperature 0.7`. Trong pipeline, dùng cùng `task["prompt"]` cho cả 4 lượt và truyền `seed=model_seed, temperature=0.7` vào `call_model`. Tính chỉ số từ verdict của từng đề vì các lượt lấy mẫu vẫn có thể trùng output hoặc cùng verdict.

Bằng chứng environment ở commit `1d84184`. Lần chấm sơ bộ trên 20 đề cho kết quả 12/20 PASS. Khi chạy lại cùng cấu hình và chấm bằng `verifier.py` tại commit `6463b71`, kết quả là 12/20 PASS (60%). Trong 8 lượt FAIL, lý do đầu tiên verifier trả về là `slot_conflict` ở 5 lượt và `not_allowed` ở 3 lượt. Cấu hình và kết quả chạy lại được ghi trong README.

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

## HoNguyenMinhSang-2A202603905

### Phần việc phụ trách

Người 1, phụ trách Environment. Triển khai [env.py](env.py), kiểm thử trong [test_env.py](test_env.py) và ghi giao diện tích hợp để nhóm nối verifier và pipeline.

### Đóng góp cụ thể

- Viết `reset(seed)` để sinh đề xếp 6 công việc vào 7 khung giờ. Cùng seed cho cùng đề, và mỗi đề có ít nhất một lịch hợp lệ. Lịch đạt yêu cầu khi có đủ mã việc, mỗi việc dùng một khung giờ được phép, không trùng giờ và thỏa thứ tự bắt buộc.
- Nối Ollama với `call_model` và chuyển nguyên văn phản hồi qua `step` để verifier chấm. Thêm cấu hình nhiệt độ và seed model để lấy nhiều mẫu trên cùng một đề.
- Cung cấp ví dụ lịch PASS và lịch FAIL do B và F trùng khung 3 trên đề seed 0 để Người 2 kiểm thử. Dùng Codex để triển khai và kiểm thử environment.

### Bằng chứng

- Bản Environment ban đầu ở commit `1d84184`. Chạy `python env.py --seed 0` hai lần để kiểm tra đề được tái lập. Chạy `python -m unittest discover -v` để kiểm tra tính tái lập, tính khả thi của đề và tham số gửi đến Ollama. Bản bổ sung tham số đạt 5/5 kiểm thử.
- Chạy pilot với `qwen3:4b-instruct` ở nhiệt độ 0, một lượt cho mỗi đề có seed từ 0 đến 19. Chấm sơ bộ được 12/20 PASS (60%) và 8 FAIL. Số liệu cuối cùng dùng `verifier.py` bản chính thức: lý do đầu tiên là trùng giờ ở 5 lượt và sai khung giờ cho phép ở 3 lượt (lần chấm sơ bộ ban đầu ghi 4 và 4).
- Thử chức năng lấy mẫu với `qwen2.5:1.5b` trên đề seed 0, ở nhiệt độ 0.7 với seed model từ 0 đến 3. Có 2 lịch khác nhau trong 4 lượt, cả 4 lượt FAIL khi chấm sơ bộ.
- Dataset nộp dùng `qwen3:4b-instruct` với 25 đề, mỗi đề 4 lượt ở nhiệt độ 0.7. Verifier của nhóm ghi nhận 13 đề luôn PASS, 11 đề luôn FAIL và **1/25 đề có cả PASS lẫn FAIL** ([`data/analysis.json`](data/analysis.json), trường `tasks_mixed`).

## NguyenThaoQuyen-2A202603895

### Phần việc phụ trách

Người 2, phụ trách Verifier. Theo thống nhất của nhóm, Người 2 chạy pipeline sinh dataset và phân tích kết quả. File: [verifier.py](verifier.py), [test_verifier.py](test_verifier.py), [docs/verifier_report.md](docs/verifier_report.md), [analyze_data.py](analyze_data.py), [data/](data/).

### Đóng góp cụ thể

- **Verifier.** `verify(task, output)` trả `PASS`/`FAIL` kèm mã lý do. PASS khi toàn bộ output là một JSON object, không khoá trùng, đúng khoá A–F, giá trị là số nguyên JSON (không `true`, `1.0`, `"7"`), mỗi việc nằm trong khung cho phép, không trùng khung và thoả mọi cặp thứ tự. `violations(task, output)` trả mọi mã lỗi của một output để thống kê dataset.
- **Thử lừa verifier.** Viết 42 ca tấn công và chạy song song với verifier ngây thơ v0 (`json.loads` rồi kiểm ràng buộc). v0 chấm PASS nhầm 6 ca (`true` thay `1`, `1.0`, khoá trùng, khoá thừa `"verdict": "PASS"`, khoá `G`, output nhồi khoảng trắng) và crash 18 ca; `verifier.py` đúng 42/42. Vá bằng kiểm kiểu số nguyên loại bool, `object_pairs_hook` bắt khoá trùng, so tập khoá chính xác, giới hạn 2000 ký tự và bắt mọi lỗi parse.
- **Kiểm chéo verifier.** Đối chiếu vét cạn với cài đặt tham chiếu độc lập trên seed 0–199: khớp toàn bộ. Kiểm thêm trên 40 output của `qwen2.5:3b` và `qwen2.5:1.5b`: khớp 40/40, và phát hiện `reason` chỉ ghi lỗi đầu nên che vi phạm thứ tự ở 13/28 output FAIL; vá bằng `violations()`.
- **Dataset.** Chạy `generate.py` với `qwen3:4b-instruct`, 25 đề × 4 lượt ở `temperature=0.7`: sinh 100, giữ 55, loại 45. Lý do loại đầu tiên: `slot_conflict` 25, `not_allowed` 20; đếm mọi lỗi: `slot_conflict` 37, `not_allowed` 20, `order_violated` 4.
- **Phân tích.** Viết `analyze_data.py` và `replay_data.py`. `analyze_data.py` chấm lại 100 dòng bằng `verify` và bằng cài đặt tham chiếu đều khớp 100/100; 100 dòng gồm 28 lịch khác nhau (15 PASS, 13 FAIL); 13 đề luôn PASS, 11 đề luôn FAIL, 1 đề có cả hai. Chạy lại 5 đề đầu cùng tham số: 20/20 dòng khớp từng byte.
- Dùng AI coding assistant (Claude Code) để viết code.

### Bằng chứng

- Verifier: commit `cb87315`, merge vào `main` qua PR #2 (`6463b71`).
- `python test_verifier.py` → `Tổng 42 ca · v1 đúng 42/42 · v0 ngây thơ: chấm ngược kết quả 6, crash 18`.
- `python -m unittest discover` → `Ran 14 tests ... OK`.
- `python verifier.py --seed 0 '{"A":7,"B":4,"C":6,"D":1,"E":2,"F":3}'` → `PASS ok`; đổi `"B":3` → `FAIL slot_conflict: B, F share slot 3`.
- `python generate.py --n 25 --k 4 --seed 0 --model qwen3:4b-instruct --temperature 0.7` → [data/stats.json](data/stats.json): `generated` 100, `kept` 55, `rejected` 45.
- `python analyze_data.py` → [data/analysis.json](data/analysis.json): `reverify_mismatch` 0, `reference_mismatch` 0, `unique_outputs` 28.
- `python replay_data.py data` (sau khi merge PR #8): lọc lại 100 output đã lưu qua `generate.run` mới, không gọi model → `kept.jsonl` không đổi, `dataset.jsonl` 15 lịch đã khử trùng, `stats.json` thêm `all_violations` và `dataset_unique` 15.

## VuNgocQuynhAnh-2A202603875

### Phần việc phụ trách

Người 3, phụ trách Dataset và README. File: [generate.py](generate.py), [test_generate.py](test_generate.py), khung [README_NHOM.md](README_NHOM.md).

### Đóng góp cụ thể

- **Pipeline.** Viết `generate.py`: `env.reset` → `env.call_model` → `verifier.verify`, ghi `kept.jsonl`, `rejected.jsonl` (mỗi dòng có `verdict`, `reason`) và `stats.json`; tự đếm sinh/giữ/loại, pass rate, số đề có cả PASS lẫn FAIL, lý do loại; `--mock` để thử vòng lặp không cần model.
- **Lỗi khi ghép.** Phát hiện `verify` trả chuỗi `"FAIL"` nhưng pipeline kiểm `if verdict`, nên giữ cả output sai (model giả luôn sai mà 9/9 dòng được giữ); ghi trong PR #3. Bản sửa trên `main` là commit `6c86975` của Người 1; tôi thêm test chặn lỗi này.
- **Khử trùng và đếm đủ lỗi** (PR #8). `dedup()` bỏ lượt PASS trùng (cùng đề + cùng JSON, bỏ qua thứ tự khoá và khoảng trắng), ghi `dataset.jsonl`; `--dedup DIR` khử trùng dữ liệu có sẵn không cần gọi model. Đếm `violations()` vào `all_violations` vì `reason` chỉ ghi lỗi đầu.
- Dùng Claude Code để hỗ trợ viết `generate.py`, test và khung README.

### Bằng chứng

- Commit `66cd2e3`, `6c89275` (PR #3); `8492a46`, `9579abc` (PR #8).
- `python -m unittest test_generate` → 4/4 OK.
- Kiểm vòng lặp không cần model: `python generate.py --mock --n 20 --k 4 --out /tmp/mock` → sinh 80, giữ 20 (12 sau khử trùng), loại 60; chạy hai lần ra giống nhau. Đây là env/model giả (phép cộng), không phải dataset nộp.
- Dataset nộp do Người 2 chạy bằng `generate.py` (xem mục của Người 2 và `data/stats.json`).
