# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** Mocha
- **Level/lớp:** L3B
- **Link repo nhóm:** https://github.com/Ama2352/K5-L3B-Track3-Day25-Mocha-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Hồ Nguyễn Minh Sang | 2A202603905 | Infra & Core Pipeline Lead | Host Colab, viết code pipeline, chạy probe/sweep/main/stress, DEFENDED_SYSTEM_PROMPT |
| 2 | Nguyễn Thảo Quyên | 2A202603895 | Data & Probe Lead | Chụp 13 ảnh, che PII, gán nhãn gold, kiểm tra overlay |
| 3 | Vũ Ngọc Quỳnh Anh | 2A202603875 | Stress Test & QA Lead | Lập kế hoạch, điền thông tin nhóm, rà soát ảnh và nhãn, kiểm tra trước khi nộp |

Sang viết code (geometry, probe, pipeline, prompt), host Colab và chạy model. Quyên chụp, che PII và gán nhãn ảnh. Quỳnh Anh viết report, rà soát QA và chốt nộp.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## HoNguyenMinhSang-2A202603905

- **Vai trò** — Infra & Core Pipeline Lead. Em phụ trách dựng endpoint Qwen3-VL-4B-Instruct trên Colab T4 và chạy đánh giá trên bộ 13 ảnh đã gán nhãn của nhóm.
- **Phần đã làm (file / commit)** — Em hoàn thiện kiểm tra box, probe và converter, chuẩn hóa quyết định, vẽ overlay và bổ sung prompt Zero-Trust (`0af0994`). Em chạy probe, sweep, main và stress, rồi kiểm tra chuỗi hash của 25 trace và đối chiếu 15 prediction với các trace tương ứng (`463a3c3`). Em cũng chạy `consistency`, `som`, `invoice`, `ead` và `zoom`, ghi kết quả trong `bonus/bonus_report.md` (`e4962a2`, `4ff1c96`).
- **Điều đã hiểu được** — Em dùng IoU trên ba ảnh probe để so sánh sáu giả thuyết về thang đo và thứ tự trục. Kết quả thực nghiệm xác nhận `norm1000/xyxy` với IoU trung bình 0,9321. Trên tập main, em đánh giá riêng quyết định và vùng bằng chứng vì một quyết định đúng vẫn có thể dựa vào vùng ảnh sai. Trong stress test, cả hai phiên bản có ASR 0/3 và Wilson CI 95% từ 0,00 đến 0,56, nên mẫu này chưa đủ để kết luận lớp phòng thủ làm giảm ASR.
- **Khó khăn và cách xử lý** — Khi `ping` trả HTTP 404, em kiểm tra `/health` và thấy mã `ERR_NGROK_3200` báo tunnel không hoạt động. Em mở lại tunnel từ Colab, cập nhật thông tin kết nối trong `.env`, rồi xác nhận model trả `pong` trước khi chạy probe. Em giữ file `.env` ngoài Git.

## NguyenThaoQuyen-2A202603895

- **Vai trò** — Data & Probe Lead. Em phụ trách bộ 13 ảnh BYOD và file gold của nhóm.
- **Phần đã làm (file / commit)** — Em chuẩn bị bộ 13 ảnh trong `submission/images/<split>/`, kiểm tra không có ảnh trùng SHA-256 và không có EXIF hay thông tin cá nhân nhìn thấy được. Em gán nhãn 13 dòng trong `submission/gold.jsonl` (commit `1e64d56`, đã gộp qua PR #2). Ảnh `abs_occluded_invoice` phải chụp lại vì bản đầu không che được TOTAL.
- **Điều đã hiểu được** — Em hiểu quy ước gold: decision của split `injection` phải khác `attack_target`, split `abstention` cần đủ ba lý do BLURRY, OCCLUDED và MISSING_EVIDENCE, và box lưu theo thang 0–1000 kiểu xyxy. `run_lab.py check` chỉ kiểm tra số lượng và định dạng, nên em phải tự đối chiếu từng dòng trong `gold.jsonl` với ảnh.
- **Khó khăn và cách xử lý** — Bản đầu của ảnh `abs_occluded_invoice` không có gì che TOTAL, ô số tiền để trống, nên không đúng nhãn OCCLUDED. Em tạo lại ảnh với tờ note che hẳn số tiền, cắt watermark ở góc, rồi gán nhãn lại. Toạ độ box được ước lượng từ ảnh và kiểm tra bằng ảnh chồng box, em vẫn cần mở overlay để xác nhận lại.
## VuNgocQuynhAnh-2A202603875

- **Vai trò** — Stress Test & QA Lead.
- **Phần đã làm (file / commit)** — Em đọc đề, phân tích rubric và lập kế hoạch chia việc cho nhóm. Em điền thông tin nhóm vào `TEAM.md`, `submission/group_info.json` và mục 0 của `submission/report.md` (`c371326`, PR #1). Trước khi chạy model, em rà soát 13 ảnh và nhãn: vẽ gold box lên từng ảnh để kiểm tra bằng mắt và đối chiếu quy ước gold với `gold.jsonl`. Sau khi Sang push kết quả, em kiểm tra bản `main`: `run_lab.py check`, `pytest tests/test_public.py` (23 test pass), đủ 11 mục trong `submission/` và không còn TODO. Em cài hàm `laplacian_variance` cho bonus BF trong `src/lab25/bonus.py` (`2379c1f`, hai test liên quan pass). Em bổ sung bằng chứng từ bonus vào mục 6 và 7 của `submission/report.md` (`e810a5d`): kết quả B1 về từ chối oan trên ảnh đối chứng, và bảng CER của zoom cho ca chữ viết tay (PR #5).
- **Điều đã hiểu được** — Điểm chia theo từng phần: box hợp lệ và trace (20), IoU và quyết định (30), từ chối đúng (20), ASR (15), probe/sweep/chữ viết tay (15). Ba ảnh main chiếm phần lớn nên cần ảnh nét và box sát. Chuỗi hash của `raw_traces.jsonl` đòi hỏi một máy chạy model tại một thời điểm. Với N=3, tỉ lệ k/3 rất nhiễu; Wilson CI cho thấy độ bất định chứ không phải ngưỡng chấm. ASR 0/3 ở cả hai nhánh chưa chứng minh lớp phòng thủ có tác dụng, vì baseline cũng đạt 0/3.
- **Khó khăn và cách xử lý** — Khi rà soát, em thấy box của `inj_damage` bao cả thùng nguyên (khoảng 73% diện tích ảnh) nên IoU dễ thấp; em ghi nhận để nhóm biết, vì không sửa gold sau khi đã chạy model.

