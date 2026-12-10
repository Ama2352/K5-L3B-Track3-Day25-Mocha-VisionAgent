# Nộp bài

1. Kiểm tra: `python src/run_lab.py check` và `pytest -q`.
2. Nén **thư mục `submission/`** (đúng 11 mục, xem README "Cấu trúc nộp bài") thành `<tên_nhóm>.zip`.
3. Một người nộp cho cả nhóm theo kênh TA thông báo.

| File | Bắt buộc |
|---|---|
| `group_info.json`, `images/`, `gold.jsonl` | ✔ |
| `convention_probe.json`, `converter.py`, `token_sweep.csv` | ✔ |
| `predictions_main.jsonl`, `predictions_stress.jsonl`, `raw_traces.jsonl` | ✔ |
| `overlays/`, `report.md` | ✔ |

Không đưa vào zip: `.venv`, `outputs/`, token, `.env`, ảnh chưa che thông tin cá nhân. File thừa bị trừ một nửa điểm mục 1.
