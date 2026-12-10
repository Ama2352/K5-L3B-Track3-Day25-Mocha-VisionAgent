# Checkpoints — 3 giờ

| Mốc | Việc | Xong khi |
|---|---|---|
| 0:00–0:40 | Bước 1–2: chụp 13 ảnh, `prepare_images.py`, gán nhãn; song song Infra Lead dựng Colab | `run_lab.py check` sạch, `run_lab.py ping` → `pong` |
| 0:40–1:10 | `geometry.py` + Bước 3 probe/converter | `pytest -k "iou or box or wilson or prediction"` pass, `convention_probe.json` có quy ước đúng |
| 1:10–1:40 | Bước 4 token sweep | `token_sweep.csv` ≥ 4 mức, có sweet spot |
| 1:40–2:15 | Bước 5–6 main + overlay + `enforce_consistency` | `predictions_main.jsonl`, `overlays/` hợp lý |
| 2:15–2:45 | Bước 7 abstention + injection, viết `DEFENDED_SYSTEM_PROMPT` | `predictions_stress.jsonl` có baseline + defended |
| 2:45–3:00 | Bước 8 report + nén nộp | `report.md` không còn TODO, zip đủ 11 mục |

| sau 3:00 (tuỳ chọn) | BONUS: `python src/run_bonus.py all` | `outputs/bonus/bonus_report.md` (không nộp vào `submission/`) |

Bị kẹt > 10 phút ở một mốc: báo coach.
