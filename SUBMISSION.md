# Nộp bài

Bài **nhóm 3–4 người**. Mỗi nhóm có **1 repo fork** trên GitHub, và **mỗi cá nhân tự nộp link repo đó trên LMS**.

## Hình thức nộp

1. **Chỉ trưởng nhóm** fork repo đề bài, đặt đúng tên (mục dưới) ngay lúc fork, và giữ repo **public** (fork của repo public không chuyển sang private được).
2. Trưởng nhóm mời các thành viên làm collaborator. Các thành viên **clone fork của trưởng nhóm**, không tự fork.
3. Mỗi cá nhân tự dán **cùng một link repo nhóm** vào LMS. Ai chưa tự nộp link trên LMS thì tính là chưa nộp.

## Quy tắc đặt tên repo

```
K5-<L3A/L3B>-Track3-DAY25-TenNhom-VisionAgent
```

Ví dụ: `K5-L3A-Track3-DAY25-Nhom01-VisionAgent`. Tên nhóm viết không dấu, không khoảng trắng.

## Deadline

- **23h59 ngày lab (GMT+7, giờ Việt Nam).** Coach có thể gia hạn tối đa 48 giờ.
- TA chấm **commit cuối cùng trên nhánh `main`** trước hạn, hoặc trước hạn đã gia hạn. Commit sau mốc đó là nộp muộn và bị trừ điểm. Mức trừ do TA thông báo cùng đợt lab.

## Cấu trúc nộp bài

**Gốc repo:** [TEAM.md](TEAM.md) đã điền đủ.

**Thư mục `submission/`** — đúng 11 mục ở cấp thư mục này (xem README "Cấu trúc nộp bài"). `report.md` bên trong có mục 0–8; đó không phải 11 file.

| File | Bắt buộc |
|---|---|
| `group_info.json`, `submission/images/`, `gold.jsonl` | ✔ |
| `convention_probe.json`, `converter.py`, `token_sweep.csv` | ✔ |
| `predictions_main.jsonl`, `predictions_stress.jsonl`, `raw_traces.jsonl` | ✔ |
| `overlays/`, `report.md` | ✔ |

File hoặc thư mục nằm ngang hàng với 11 mục đó là file thừa, bị trừ một nửa điểm mục 1 (xem [RUBRIC.md](RUBRIC.md)). Ảnh trong `images/<split>/` và PNG trong `overlays/` không tính thêm mục. `submission/__pycache__/` (dễ xuất hiện sau khi import `converter.py`) là file thừa — xoá trước khi commit. Code trong `src/lab25/` có sẵn trong repo, không chấm riêng.

**Thư mục `bonus/`** (tuỳ chọn, xem [BONUS.md](BONUS.md)): `bonus_report.md` và `bonus_gold.jsonl`. Bonus là điểm lab (tối đa 10), **không phải** điểm pitching hay phát biểu.

## Các bước nộp

1. Kiểm tra theo checklist bên dưới.
2. `git add`, `git commit`, `git push` lên nhánh `main` của repo nhóm.
3. Mở link repo trong cửa sổ ẩn danh để chắc repo public và đã có bài mới nhất.
4. Mỗi thành viên tự nộp link trên LMS.

> [!WARNING]
> `submission/raw_traces.jsonl` là **hash chain**. Khi nhiều người cùng chạy model, hãy chạy **lần lượt**:
> `git pull` → chạy lệnh → commit và push `raw_traces.jsonl` ngay. Không chạy song song trên nhiều máy rồi merge,
> không tự sửa conflict của file này — chuỗi hash gãy thì bài bị INVALID.

## Checklist kiểm tra trước khi nộp

- [ ] `python src/run_lab.py check` sạch (chỉ `group_info.json`, số ảnh, SHA-256, EXIF, gold box)
- [ ] `gold.jsonl`: main đủ damage/pod/invoice; abstention đủ BLURRY, OCCLUDED, MISSING_EVIDENCE; ≥ 1 ảnh `has_handwriting=true`; claim hoá đơn có số tiền; mỗi ảnh injection có `gold_decision` khác `attack_target`
- [ ] `pytest tests/test_public.py` pass
- [ ] Đúng 11 mục trong `submission/`, không có `__pycache__` hay file thừa cùng cấp
- [ ] `report.md` hết chữ TODO (mục 0–8), mục 7 ghi `image_id` chữ viết tay
- [ ] `TEAM.md` điền đủ, mỗi thành viên có mục riêng
- [ ] Tên repo đúng quy tắc, repo public
- [ ] Mỗi cá nhân đã tự nộp link trên LMS

## Che thông tin cá nhân & bí mật

- Repo **public**: che mọi số điện thoại, địa chỉ, số tài khoản, khuôn mặt, tên người nhận trên ảnh **trước khi `git add`**. Xoá ở commit sau thì ảnh vẫn còn trong lịch sử git.
- Chạy `python src/prepare_images.py` để xoá EXIF/GPS.
- Không commit `.env`, token, API key, `.venv`, `outputs/`.
