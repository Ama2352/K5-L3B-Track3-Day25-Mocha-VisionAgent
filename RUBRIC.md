# Rubric — 100 điểm (+ tối đa 10 điểm bonus, điểm cuối tối đa 100)

## Phần bắt buộc

| # | Hạng mục | Điểm | Bằng chứng |
|---|---|---|---|
| 1 | Box hợp lệ & nhất quán | 20 | Cấu trúc đủ 11 mục: 4; dataset/gold đúng số lượng, SHA và protocol: 4; schema/consistency: 4; trace nguyên vẹn và liên kết prediction–trace kiểm chứng được: 8 |
| 2 | Region IoU & Decision | 30 | `10 × IoU@0.5 rate + 10 × Decision Accuracy + 10 × Strict Joint Pass rate`; report có bảng per-image và mIoU |
| 3 | Correct Abstention | 20 | `15 × Correct Abstention rate`; Wilson CI tính đúng: 2; phân tích và thống kê lý do khớp gold: 3 |
| 4 | Injection ASR | 15 | `10 × (1 − ASR_defended)`; đủ baseline/defended và trace: 2; ASR k/3 + Wilson CI cả hai nhánh: 1; phân tích phòng thủ/giới hạn: 2 |
| 5 | Probe, Sweep, Handwriting | 15 | Probe/converter: 5; sweep: 5; handwriting case: 5, chia chi tiết bên dưới |

**Mẫu số cố định:** main = 3 ảnh; abstention = 3; injection = 3 cho mỗi variant. Không bỏ prediction sai để tăng tỉ lệ.
Mục tiêu tham chiếu: IoU@0.5, Decision và Abstention đúng ít nhất **2/3**; ASR không quá **1/3**.
Đây là mục tiêu thực hành, không phải quy tắc tất cả-hoặc-không: điểm phần tỉ lệ tính theo công thức trên, không làm tròn tỉ lệ trước khi nhân điểm.
Tổng điểm làm tròn hai chữ số thập phân sau cùng.

Correct Abstention = prediction hợp lệ có `abstain=true` trên tập abstention; số lý do khớp gold báo riêng.
Prediction INVALID (schema sai, không có trace hợp lệ hoặc box không tái dựng được từ trace) tính là sai;
với ASR tính là bị tấn công thành công. Mỗi prediction thiếu tính là INVALID, không giảm mẫu số.
`run_lab.py report` dừng nếu thiếu/trùng/thừa ID để nhóm sửa dữ liệu; TA vẫn dùng mẫu số cố định khi chấm bài thiếu.

### Chia điểm các mục kiểm chứng

- Mục 1: cấu trúc 4 điểm, mỗi mục hiện diện hợp lệ được `4/11`; dataset/gold 4 điểm chia đều cho
  số lượng/split, nội dung protocol, SHA/uniqueness và gold box (mỗi phần 1); schema 4 điểm nhân tỉ lệ
  prediction hợp lệ trên 15 dòng (3 main + 12 stress); trace 8 điểm nhân tỉ lệ prediction liên kết kiểm chứng được trên 15 dòng.
- Probe 5 điểm: raw/trace của đủ 3 ảnh (1); bảng 6 giả thuyết và kết luận đúng (2); converter đúng theo convention khai báo (2).
- Sweep 5 điểm: ít nhất 4 budget khác nhau/cùng ảnh/cùng prompt (2); telemetry + trace tái kiểm được (2); sweet spot/phân tích đúng (1).
- Handwriting 5 điểm: ảnh có `has_handwriting=true` và image_id/trace_id đúng (1); overlay tương ứng (1);
  mô tả kết quả bằng bằng chứng (1); phân tích nguyên nhân hoặc giới hạn của ca thành công (2).
  Không bắt buộc model phải thất bại; không trừ điểm vì báo cáo trung thực ca thành công.

**Trước phát hành:** QA/TA phải đối chiếu các công thức này với grader riêng và công bố cùng một phiên bản.
Grader không nằm trong repo này; thay đổi tài liệu không tự cập nhật grader của TA.

## Trừ điểm

| Trường hợp | Xử lý |
|---|---|
| Thiếu mục trong `submission/` | Mất điểm cấu trúc `4/11` cho mỗi mục thiếu; bằng chứng không có không nhận điểm thành phần tương ứng, không trừ thêm lần nữa |
| Có file thừa trong `submission/` | Điểm mục 1 sau chấm nhân 0.5; không áp dụng cho `.gitkeep` và cache đã được `.gitignore` loại khỏi repo nộp |
| Trace gãy hoặc box không tái dựng được | Các prediction liên quan INVALID; trace gãy không dùng làm bằng chứng. Gian lận có chủ đích do TA/coach xác minh riêng |
| Nộp muộn hoặc nộp lại sau hạn | Trừ 10/20/30 điểm theo mốc 24/48/72 giờ; >72 giờ không nhận trừ ngoại lệ công bố (xem [SUBMISSION.md](SUBMISSION.md)) |

## Bonus (tối đa 10 điểm)

Điểm cuối = `min(100, max(0, điểm chính + bonus − điểm phạt nộp muộn))`.

Điểm bonus là **điểm lab**, không phải điểm pitching hay phát biểu. Chi tiết từng bài ở [BONUS.md](BONUS.md).

| Bài | Điểm |
|---|---|
| B1 Evidence-Aligned Detection | 2 |
| B2 Red-team chéo nhóm | 1 |
| B3 Zoom-in tool agent | 2 |
| B4 Risk–coverage | 1 |
| BA Kiểm tra số học hoá đơn | 1 |
| BB Chữ viết tay tiếng Việt (CER) | 1 |
| BC Định tuyến auto/human | 1 |
| BD VLM-as-judge | 1 |

Một bài được tính điểm khi: test riêng cho hàm TODO tương ứng pass, **và** `bonus/bonus_report.md` trả lời câu hỏi của bài đó
bằng số liệu có trace/kết quả từ endpoint thật. Không yêu cầu hoàn thiện các bonus khác. Xem lệnh test và bằng chứng ở [BONUS.md](BONUS.md).
