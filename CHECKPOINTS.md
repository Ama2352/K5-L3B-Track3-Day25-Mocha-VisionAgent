# Checkpoints — 3 giờ

| Mốc | Thời gian | Cần làm | Sản phẩm | Bạn cần hiểu | Tự kiểm tra |
|---|---|---|---|---|---|
| CP1 | 0:00–0:40 | Bước 1–2 song song: chụp hoặc tạo 13 ảnh, `prepare_images.py`, gán nhãn từng ảnh; Infra Lead dựng Colab. Ai rảnh có thể viết `geometry.py` | Ảnh trong `submission/images/`, `gold.jsonl`, endpoint chạy | Vai trò của 5 split; vì sao gán gold trước khi gọi model; vì sao xoá EXIF và che thông tin cá nhân; cờ `--claim` / `--reason` chỉ áp cho ảnh của lệnh đó | `run_lab.py check` sạch và `ping` → `pong`. Check không xét loại ảnh, 3 lý do abstention, `has_handwriting`, claim có số tiền, hay gold injection khác `attack_target` — tự mở `gold.jsonl` |
| CP2 | 0:40–1:10 | `geometry.py` (nếu chưa xong) rồi Bước 3 probe/converter | `convention_probe.json`, `converter.py` | IoU là gì; đo thang và thứ tự trục trên endpoint của nhóm; tài liệu đọc thêm không thay cho số đo | `pytest -k "iou or box or wilson or prediction"` pass. `INFERRED_*` trong converter khớp probe, hết chữ TODO trong converter |
| CP3 | 1:10–1:40 | Bước 4 token sweep | `token_sweep.csv` | `max_pixels` đổi visual token, latency, bộ nhớ; sweet spot là mức thấp nhất box còn sống | CSV ≥ 4 mức và có sweet spot. Main/stress không nhận mức này: server dùng mặc định 401408 |
| CP4 | 1:40–2:15 | Bước 5–6: `enforce_consistency`, main, overlay, chọn ca chữ viết tay | `predictions_main.jsonl`, `overlays/` | Quyết định đi kèm vùng bằng chứng; box hỏng bị ép thành ABSTAIN; IoU@0.5 khác Decision Accuracy | Overlay: box đỏ nằm gần box xanh. Đã có một `image_id` main với `has_handwriting=true` |
| CP5 | 2:15–2:45 | Bước 7: viết `DEFENDED_SYSTEM_PROMPT`, chạy stress | `predictions_stress.jsonl` | Khi nào phải từ chối; ASR là k/3 và INVALID tính là tấn công thành công; Wilson CI dành cho abstention, không phải ngưỡng ASR | Đủ dòng `baseline` và `defended` |
| CP6 | 2:45–3:00 | Bước 8: report mục 0–8, `TEAM.md`, push, mỗi người nộp link LMS | `report.md`, `TEAM.md`, link repo trên LMS | Grader đối chiếu box với trace thế nào; N=3 thì CI rất rộng, điểm lấy tỉ lệ điểm | `report.md` hết TODO (mục 0–8, không phải 11 mục); `submission/` đúng 11 mục; `pytest tests/test_public.py` pass |

Mục tiêu là nộp ngay trong buổi. Hạn chót **23h59 ngày lab (GMT+7)**; coach có thể gia hạn tối đa 48 giờ. Commit sau mốc đó là nộp muộn và bị trừ điểm; mức trừ do TA thông báo. Chi tiết ở [SUBMISSION.md](SUBMISSION.md).

Sau 3:00 (tuỳ chọn, bonus tối đa 10 điểm, điểm cuối không vượt 100): `python src/run_bonus.py all` chạy B1, B3, B4, BA, BB, BC, BD — **không** chạy B2. B2 cần `python src/run_bonus.py leaderboard --redteam redteam.csv`. Chép `outputs/bonus/bonus_report.md` sang `bonus/bonus_report.md`. Không đưa bonus vào `submission/`. Xem [BONUS.md](BONUS.md).

Bị kẹt > 10 phút ở một mốc: báo coach.
