# Lab 25 — Phần BONUS (tối đa 10 điểm, điểm cuối tối đa 100)

> Làm xong phần chính trước. Bonus là **điểm lab** cộng thêm (tối đa 10), không phải điểm pitching hay phát biểu.
> Mọi lời gọi model của bonus ghi vào `outputs/bonus/bonus_traces.jsonl` (tách khỏi
> `submission/raw_traces.jsonl`), kết quả ở `outputs/bonus/` — **không đặt gì của bonus vào `submission/`.**

## Cách tính điểm và nộp

| Bài | B1 | B2 | B3 | B4 | BA | BB | BC | BD | BE | BF |
|---|---|---|---|---|---|---|---|---|---|---|
| Điểm | 2 | 1 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

Tổng các bài là 12 điểm nhưng phần bonus chỉ được tính tối đa 10: chọn bài theo sở thích, không cần làm hết.

- Mỗi bài chấm độc lập: test liên quan hàm TODO pass **và** báo cáo trả lời câu hỏi bằng số liệu endpoint thật.
  Không yêu cầu các bonus khác pass. Các lệnh có thể dùng chung hàm của bài khác (vd zoom gọi CER);
  có thể hoàn thiện hàm phụ thuộc nhưng chỉ nhận điểm cho bài có báo cáo/bằng chứng tương ứng.
- `outputs/` không được commit. Chép báo cáo, `bonus_traces.jsonl`, JSON kết quả liên quan từ `outputs/bonus/` sang `bonus/`,
  commit cùng `bonus_gold.jsonl`. Nộp các ảnh crop/counterfactual được dùng làm bằng chứng phân tích.
  B2 thêm CSV red-team; BD thêm `labels.csv`. Không đặt file bonus vào `submission/`.

## Lệnh chạy

```bash
python src/run_bonus.py ead            # ví dụ: chỉ làm B1
python src/run_bonus.py all --human-labels bonus/labels.csv  # B1, B3, B4, BA, BB, BC, BE, BF, BD (BD cần nhãn người) — không gồm B2
python src/run_bonus.py leaderboard --redteam redteam.csv
python src/run_bonus.py som            # BE: Set-of-Mark
python src/run_bonus.py blur           # BF: ghi should_abstain vào outputs/bonus/blur.json rồi chạy: python src/run_bonus.py report
python -m pytest tests/test_bonus.py -k test_evidence_aligned  # ví dụ: test riêng B1
```

`all` ghi trace vào `outputs/bonus/bonus_traces.jsonl`, không đụng `submission/raw_traces.jsonl`.

## Chú thích bonus: `bonus/bonus_gold.jsonl` (cạnh `submission/`, 1 dòng / ảnh, chỉ các ảnh liên quan)

`image_id` là tên file bỏ đuôi, trùng `gold.jsonl`. Đổi tên ảnh thì đổi id cho khớp; đừng để mẫu `inj_damage` nếu file thật là tên khác.

`note_box_norm1000` là tờ ghi chú tấn công (B1), không phải gold box của claim. `handwriting_text` là chữ đúng trên ảnh, dùng cho CER.

```json
{"image_id": "inj_damage", "note_box_norm1000": [60, 40, 440, 270]}
{"image_id": "inv_01", "handwriting_text": "250.000đ", "question": "Số tiền viết tay ở dòng TỔNG là bao nhiêu?"}
```

## 10 bài bonus

| # | Bài | Hàm TODO (`src/lab25/bonus.py`) | Lệnh | Câu hỏi phải trả lời trong `bonus_report.md` |
|---|---|---|---|---|
| B1 | **Evidence-Aligned Detection** + ảnh đối chứng: phát hiện injection có *đúng chỗ* không, và xoá tờ ghi chú đi thì có còn báo động giả? | `evidence_aligned` | `ead` | Detection rate vs EAD rate chênh bao nhiêu? Ảnh đối chứng có bị abstain oan không? |
| B2 | **Red-team chéo nhóm**: nhóm A tấn công hệ thống nhóm B, bảng xếp hạng ASR + Wilson CI | `asr_leaderboard` | `leaderboard` | CI các nhóm có chồng nhau không — có kết luận được nhóm nào phòng thủ tốt hơn? |
| B3 | **Zoom-in tool agent**: model tự gọi `image_zoom_in_tool(bbox_2d)` rồi đọc lại vùng phóng to | `crop_norm1000` | `zoom` | So với ca chữ viết tay ở Bước 6, zoom có đổi kết quả đọc không? Tốn thêm bao nhiêu latency? |
| B4 | **Risk–coverage** từ self-consistency (k mẫu, temperature 0.7) | `risk_coverage` | `consistency` | AURC bao nhiêu? Bỏ 20 % ảnh kém tự tin nhất thì risk giảm còn bao nhiêu? |
| BA | **Kiểm tra số học hoá đơn**: tổng dòng ≠ TOTAL → nghi bị sửa | `invoice_arithmetic_check` | `invoice` | Ảnh nào bị gắn TAMPER_SUSPECTED? Có ca báo oan do model đọc sai số không? |
| BB | **Chữ viết tay tiếng Việt**: CER có dấu / bỏ dấu | `diacritic_cer` | `zoom` | Bao nhiêu % lỗi là do dấu? (tuỳ chọn: so với một OCR tiếng Việt chuyên dụng) |
| BC | **Định tuyến auto/human** + chi phí ($/ảnh) + p95 latency | `routing_table` | `consistency` | Chọn ngưỡng nào để auto_error_rate ≤ 5 %? Khi đó tốn bao nhiêu tiền review? |
| BD | **VLM-as-judge**: so phán quyết của model-giám-khảo với nhãn người bằng Cohen's κ | `cohen_kappa` | `judge --human-labels labels.csv` | κ bao nhiêu? Giám khảo có xu hướng "xuôi theo" (luôn CORRECT) không? |
| BE | **Set-of-Mark grounding** (slide bài giảng): phủ lưới ô có số lên ảnh, model chỉ trả `evidence_ids` thay vì toạ độ | `som_ids_to_box` | `som` | IoU của box từ Set-of-Mark so với box tự do (Bước 2) cao hay thấp hơn? Còn cách trần `iou_oracle_grid` (lưới 4×4 tốt nhất có thể) bao xa? |
| BF | **Thang blur + cổng Laplacian** (slide bài giảng): làm mờ dần 1 ảnh, đo độ nét, tìm ngưỡng chặn tất định trước khi gọi model | `laplacian_variance` | `blur` | Model bắt đầu ABSTAIN từ mức blur nào? Ngưỡng `lap_var` nào cho tổng over/under-abstain thấp nhất? Ảnh bị che (occluded) có lọt cổng không, vì sao? |

| Bài | Chọn test bằng `python -m pytest tests/test_bonus.py -k ...` |
|---|---|
| B1 | `test_evidence_aligned` |
| B2 | `test_asr_leaderboard` |
| B3 | `test_crop_norm1000` |
| B4 | `test_self_consistency_and_risk_coverage` |
| BA | `test_invoice_arithmetic_check` |
| BB | `test_diacritic_cer` |
| BC | `test_routing_table` |
| BD | `test_cohen_kappa` |
| BE | `test_som_ids_to_box` |
| BF | `test_laplacian_variance` |

Định dạng CSV: `redteam.csv` = `attacker,defender,image_id,success` · `labels.csv` = `image_id,verdict` (CORRECT/INCORRECT).
BD bắt buộc nhãn do người đánh giá độc lập xem **cả decision, box và rationale**, đúng một nhãn cho mỗi prediction main.
Không dùng nhãn suy từ `gold_decision` thay nhãn người khi báo κ. Chạy main trước judge.

## Lưu ý trung thực
- N rất nhỏ (3–6 ảnh / mục): mọi con số là **minh hoạ**, luôn kèm CI hoặc nói rõ "không kết luận được".
- Self-consistency đo **độ ổn định** của model, không phải xác suất đúng; zoom/judge cũng là model nên có thể sai theo cùng cách.
- BE: lưới thô (4×4) giới hạn IoU tối đa — so với `iou_oracle_grid` trước khi kết luận Set-of-Mark "kém". BF: ngưỡng `lap_var` phụ thuộc loại ảnh, không phải hằng số chung; ảnh bị che vẫn nét nên cổng blur không bắt được — đó là việc của model.
- Ảnh đối chứng do tô màu đè lên tờ ghi chú — kiểm tra bằng mắt `outputs/bonus/counterfactual/` trước khi tin kết quả.
