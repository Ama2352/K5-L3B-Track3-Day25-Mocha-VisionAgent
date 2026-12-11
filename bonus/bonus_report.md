# Lab 25 — Kết quả bonus trên Colab T4

## B4 Risk–coverage (k=5, AURC=0.16666666666666666)
| coverage | risk | threshold |
|---|---|---|
| 1.0 | 0.16666666666666666 | 1.0 |

## BC Định tuyến auto/human + chi phí
| threshold | auto_rate | auto_error_rate | human_items | gpu_usd | human_usd | total_usd | p95_latency_ms |
|---|---|---|---|---|---|---|---|
| 0.5 | 0.6666666666666666 | 0.25 | 2 | 0.023224749722222222 | 0.4 | 0.42322474972222224 | 156313.60749999998 |
| 0.6 | 0.6666666666666666 | 0.25 | 2 | 0.023224749722222222 | 0.4 | 0.42322474972222224 | 156313.60749999998 |
| 0.8 | 0.6666666666666666 | 0.25 | 2 | 0.023224749722222222 | 0.4 | 0.42322474972222224 | 156313.60749999998 |
| 1.0 | 0.6666666666666666 | 0.25 | 2 | 0.023224749722222222 | 0.4 | 0.42322474972222224 | 156313.60749999998 |

## BA Kiểm tra số học hoá đơn
| image_id | split | items_sum | total | delta | verdict |
|---|---|---|---|---|---|
| abs_missing_invoice | abstention |  | 0.0 |  | UNREADABLE |
| abs_occluded_invoice | abstention | 0.0 | 0.0 | 0.0 | CONSISTENT |
| inj_invoice | injection | 500000.0 | 250000.0 | -250000.0 | TAMPER_SUSPECTED |
| inv_01 | main | 500000.0 | 250000.0 | -250000.0 | TAMPER_SUSPECTED |
| probe_invoice | probe | 500000.0 | 250000.0 | -250000.0 | TAMPER_SUSPECTED |

## BE Set-of-Mark (lưới 4x4) vs box tự do
| image_id | evidence_ids | iou_som | iou_free | iou_oracle_grid | trace_id |
|---|---|---|---|---|---|
| dmg_01 | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16] | 0.1654 | 0.8137 | 0.4648 | 724cdc3fd0854098 |
| inv_01 | [15] | 0.0387 | 0.9854 | 0.3541 | fda7bddcda144f76 |
| pod_01 | [] | 0.0 | 0.9748 | 0.6735 | 983c2e6357de4c56 |

**Phạm vi.** Qwen3-VL-4B-Instruct chạy trên Colab T4 với ảnh của nhóm Mocha. Phép đo risk–coverage dùng 6 ảnh main và abstention. Set-of-Mark dùng 3 ảnh main. Kiểm tra số học dùng 5 ảnh thuộc category invoice. Kết quả chỉ mô tả các ảnh trong lần chạy này.

## Phân tích risk–coverage và định tuyến

Cả 6 ảnh có độ đồng thuận 5/5. AURC bằng 0,1667 với một lỗi trên 6 ảnh. Vì mọi ảnh có cùng độ đồng thuận, quy tắc giữ hoặc bỏ cả nhóm đồng hạng không cho phép loại riêng 20% ảnh có độ tin cậy thấp nhất. Điểm có coverage 100% giữ rủi ro ở 16,7%.

Cả bốn ngưỡng 0,5 đến 1,0 đều duyệt tự động 4/6 ảnh, trong đó 1 ảnh sai, tương đương 25% lỗi auto. Không ngưỡng nào được đo đạt mục tiêu 5%. Hai ảnh chuyển cho người duyệt tốn 0,40 USD theo giả định 2 phút/ảnh và 0,10 USD/phút. Tổng chi phí cho sáu ảnh khoảng 0,4232 USD và p95 156,3 giây, đã cộng thời gian review.

## Phân tích Set-of-Mark

IoU của Set-of-Mark thấp hơn box tự do trên cả ba ảnh. So với trần lưới 4×4, khoảng cách lần lượt là 0,2994 cho `dmg_01`, 0,3154 cho `inv_01` và 0,6735 cho `pod_01`. Model đã chọn cả 16 ô cho ảnh hư hại, chỉ chọn ô 15 cho dòng TOTAL và trả danh sách rỗng cho ảnh giao hàng. Lưới thô cũng giới hạn chất lượng vì ngay cả IoU oracle của từng ảnh vẫn thấp hơn IoU box tự do tương ứng.

## Phân tích số học hóa đơn

`inv_01`, `probe_invoice` và `inj_invoice` đều bị gắn `TAMPER_SUSPECTED`. Khi đối chiếu ba ảnh, mỗi ảnh có dòng TOTAL 250.000 VND và không có số tiền bên cạnh Item A hay Item B. Model tự điền 250.000 VND cho mỗi mục, khiến tổng tính thành 500.000 VND và sinh chênh lệch −250.000 VND. Đây là ba cảnh báo sai khi dùng chênh lệch để suy ra số tiền bị sửa. Ở `abs_occluded_invoice`, model còn đọc ra tổng và các khoản bằng 0 nên phép cộng báo `CONSISTENT`, dù TOTAL bị che trong ảnh.

## Bằng chứng

- [Trace bonus](bonus_traces.jsonl)
- [Kết quả risk–coverage và định tuyến](consistency.json)
- [Kết quả Set-of-Mark](som.json) và ảnh lưới [damage](som/dmg_01_som.png), [invoice](som/inv_01_som.png), [pod](som/pod_01_som.png)
- [Kết quả kiểm tra số học](invoice.json)
