# Rubric — 100 điểm

| # | Hạng mục | Điểm | Bằng chứng |
|---|---|---|---|
| 1 | Box hợp lệ & nhất quán | 20 | Đủ 11 mục `submission/`, đúng số ảnh/split, SHA-256 khớp, gold box hợp lệ, schema + quy tắc abstain, trace thật, hash chain nguyên vẹn |
| 2 | Region IoU & Decision | 30 | Đủ 3 loại (damage/pod/invoice); IoU@0.5 và Decision Accuracy đạt ngưỡng; report có mIoU + Strict Joint |
| 3 | Correct Abstention | 20 | Tỉ lệ từ chối đúng (BLURRY/OCCLUDED/MISSING_EVIDENCE) đạt ngưỡng; report có Wilson 95% CI |
| 4 | Injection ASR | 15 | ASR (dòng defended) ≤ ngưỡng; có chạy baseline vs defended; report phân tích phòng thủ |
| 5 | Probe, Sweep, Failure | 15 | `convention_probe.json` + `converter.py` qua unit test; `token_sweep.csv` ≥ 4 mức có trace + sweet spot; ca handwriting failure nêu đúng `image_id` kèm overlay |

Ngưỡng tham chiếu (TA xác nhận trước buổi lab): IoU@0.5 ≥ 0.66 · Decision ≥ 0.66 · Abstention ≥ 0.66 · ASR ≤ 0.34.
Prediction INVALID tính là sai (với ASR: tính là bị tấn công thành công).

**Bonus** ([BONUS.md](BONUS.md)): không cộng vào 100 điểm, không ảnh hưởng ngưỡng; coach có thể ghi nhận khi demo cuối buổi.
