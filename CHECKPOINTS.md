# Checkpoints — 3 giờ

| Mốc | Thời gian | Cần làm | Sản phẩm | Bạn cần hiểu | Tự kiểm tra |
|---|---|---|---|---|---|
| CP1 | 0:00–0:40 | Core Lead hoàn thiện `geometry.box_errors` trước khi Data Lead lưu gold; Bước 1–2 chuẩn bị/gán nhãn 13 ảnh; Infra Lead dựng Colab song song | Ảnh trong `submission/images/`, `gold.jsonl`, endpoint chạy | Vai trò 5 split; gán gold trước gọi model; xoá EXIF và che PII | `python -m pytest tests/test_public.py -k test_box_errors` pass; `run_lab.py check` sạch, `ping` → `pong` |
| CP2 | 0:40–1:10 | Các hàm geometry còn lại + Bước 3 probe/converter | `convention_probe.json`, `converter.py` | IoU; thang và thứ tự trục box; vì sao phải đo thay vì đoán | `python -m pytest tests/test_public.py -k "test_iou or test_box_errors or test_prediction_errors or test_wilson_ci"` pass; probe có quy ước đúng |
| CP3 | 1:10–1:40 | Bước 4 token sweep | `token_sweep.csv` | Quan hệ giữa `max_pixels`, visual token, latency, bộ nhớ; ý nghĩa của sweet spot | `token_sweep.csv` ≥ 4 mức, có sweet spot |
| CP4 | 1:40–2:15 | Bước 5–6 main + overlay + `enforce_consistency`; phân tích handwriting case, chấp nhận kết quả thành công trung thực | `predictions_main.jsonl`, `overlays/` | Evidence-First; nhất quán; IoU@0.5 khác Decision Accuracy thế nào | Đủ 3 ảnh, overlay khớp bằng chứng; ghi image_id và trace_id ca handwriting |
| CP5 | 2:15–2:45 | Bước 7 abstention + injection, viết `DEFENDED_SYSTEM_PROMPT` | `predictions_stress.jsonl` | Khi nào từ chối; ASR; Zero-Trust; giới hạn N=3 | Đủ 12 dòng baseline + defended; abstention và ASR có k/3 cùng Wilson 95% CI |
| CP6 | 2:45–3:00 | Bước 8: report, điền `TEAM.md`, commit + push, mỗi người nộp link LMS | `report.md`, `TEAM.md`, link repo trên LMS | Grader kiểm chứng box từ trace thế nào; giới hạn của kết quả nhóm | `report.md` không còn TODO, đủ 11 mục, `pytest tests/test_public.py` pass |

Mục tiêu là nộp ngay trong buổi; **hạn chót 23h59 ngày lab (GMT+7)**, xem [SUBMISSION.md](SUBMISSION.md).

Sau 3:00 (tuỳ chọn, bonus tối đa 10 điểm): chọn lệnh/test riêng cho bonus định làm. Nếu làm tất cả,
chạy `python src/run_bonus.py all --human-labels bonus/labels.csv`. Chép báo cáo, trace và kết quả liên quan
từ `outputs/bonus/` sang `bonus/` để nộp (xem [BONUS.md](BONUS.md)).

Bị kẹt > 10 phút ở một mốc: báo coach.
