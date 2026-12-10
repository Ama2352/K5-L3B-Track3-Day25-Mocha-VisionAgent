# Nộp bài

Bài **nhóm 3–4 người**. Mỗi nhóm có **1 repo fork** trên GitHub, và **mỗi cá nhân tự nộp link repo đó trên LMS**.

## Hình thức nộp

1. **Chỉ trưởng nhóm** fork repo đề bài, đặt đúng tên (mục dưới) ngay lúc fork, và giữ repo **public** (fork của repo public không chuyển sang private được).
2. Trưởng nhóm mời các thành viên làm collaborator. Các thành viên **clone fork của trưởng nhóm**, không tự fork.
3. Mỗi cá nhân tự dán **cùng một link repo nhóm** vào LMS. Ai chưa tự nộp link trên LMS thì tính là chưa nộp.

## Quy tắc đặt tên repo

```
K5-<LevelHoacLop>-Track3-DAY25-TenNhom-VisionAgent
```

Ví dụ: `K5-L3-Track3-DAY25-Nhom01-VisionAgent` hoặc `K5-L4-Track3-DAY25-Nhom01-VisionAgent`.
Dùng mã level/lớp thực tế do coach công bố; nếu lớp có mã riêng thì dùng đúng mã đó.
Tên nhóm viết không dấu, không khoảng trắng. Giữ `Track3` và `DAY25`.

## Deadline

- **23h59 ngày lab, Asia/Ho_Chi_Minh (UTC+7).** Chỉ áp dụng hạn khác khi key coach công bố trong vòng
  48 giờ sau lab; thông báo phải ghi ngày, giờ và múi giờ của deadline mới.
- Khi nộp LMS, mỗi người ghi link repo và **commit SHA trên `main`** của bản nhóm muốn chấm.
  Bản đúng hạn phải được nộp trên LMS và có trên GitHub trước deadline. Timestamp commit cục bộ không thay thế thời điểm nộp.
- Muốn sửa bài sau hạn: push bản mới, nộp lại SHA trên LMS; bản mới được tính thời điểm nộp lại và áp dụng mức phạt bên dưới.
  Nếu không nộp lại, TA chấm SHA đã chốt, không tự lấy commit mới nhất sau hạn.

| Thời gian trễ so với deadline áp dụng | Điểm phạt |
|---|---:|
| Không quá 24 giờ | 10 |
| Trên 24 đến 48 giờ | 20 |
| Trên 48 đến 72 giờ | 30 |
| Trên 72 giờ | Không nhận, trừ ngoại lệ được key coach công bố |

Điểm cuối = `min(100, max(0, điểm chính + bonus − điểm phạt))`.
Mỗi cá nhân chưa tự nộp LMS vẫn tính là chưa nộp dù nhóm đã push đúng hạn.

## Cấu trúc nộp bài

**Gốc repo:** [TEAM.md](TEAM.md) đã điền đủ.

Trong lab này, `submission/report.md` là báo cáo nhóm; phần `# Cá nhân` trong `TEAM.md` là báo cáo đóng góp
và điều đã học của từng người. Đây là cách quy đổi báo cáo nhóm/cá nhân từ skeleton-lab; không tạo thêm `report/team/`.

**Thư mục `submission/`** — đúng 11 mục ở cấp thư mục này (xem README "Cấu trúc nộp bài"). `report.md` bên trong có mục 0–8; đó không phải 11 file:

| File | Bắt buộc |
|---|---|
| `group_info.json`, `images/`, `gold.jsonl` | ✔ |
| `convention_probe.json`, `converter.py`, `token_sweep.csv` | ✔ |
| `predictions_main.jsonl`, `predictions_stress.jsonl`, `raw_traces.jsonl` | ✔ |
| `overlays/`, `report.md` | ✔ |

File hoặc thư mục nằm ngang hàng với 11 mục đó là file thừa, bị trừ một nửa điểm mục 1 (xem [RUBRIC.md](RUBRIC.md)). Ảnh trong `images/<split>/` và PNG trong `overlays/` không tính thêm mục. `submission/__pycache__/` (dễ xuất hiện sau khi import `converter.py`) là file thừa — xoá trước khi commit. Code trong `src/lab25/` có sẵn trong repo, không chấm riêng.

**Thư mục `bonus/`** (tuỳ chọn, xem [BONUS.md](BONUS.md)): báo cáo, chú thích, trace và kết quả JSON liên quan;
BD thêm `labels.csv`, B2 thêm CSV red-team. Bonus là điểm lab (tối đa 10), **không phải** điểm pitching hay phát biểu.

## Các bước nộp

1. Kiểm tra theo checklist bên dưới.
2. `git add`, `git commit`, `git push` lên nhánh `main` của repo nhóm.
3. Mở link repo trong cửa sổ ẩn danh để chắc repo public và đã có bài mới nhất.
4. Mỗi thành viên tự nộp link và commit SHA trên LMS.

> [!WARNING]
> `submission/raw_traces.jsonl` là **hash chain**. Khi nhiều người cùng chạy model, hãy chạy **lần lượt**:
> `git pull` → chạy lệnh → commit và push `raw_traces.jsonl` ngay. Không chạy song song trên nhiều máy rồi merge,
> không tự sửa conflict của file này — chuỗi hash gãy thì bài bị INVALID.

## Checklist kiểm tra trước khi nộp

- [ ] `python src/run_lab.py check` sạch (lệnh này chỉ kiểm tra `group_info.json`, ảnh và `gold.jsonl`)
- [ ] MSSV đầy đủ/không trùng; mỗi ảnh có đúng một gold row, image_id duy nhất
- [ ] Main đủ damage/pod/invoice, ≥ 1 ảnh `has_handwriting=true`, claim hoá đơn có số tiền; abstention đủ ba lý do; injection có gold khác attack_target
- [ ] `pytest tests/test_public.py` pass
- [ ] Đúng 11 mục trong `submission/`, không có `__pycache__` hay file thừa cùng cấp
- [ ] `report.md` hết chữ TODO (mục 0–8), mục 7 ghi `image_id` chữ viết tay
- [ ] `TEAM.md` điền đủ, mỗi thành viên có mục riêng
- [ ] Tên repo đúng quy tắc, repo public
- [ ] Mỗi cá nhân đã tự nộp link trên LMS
- [ ] Mỗi cá nhân ghi cùng SHA của bản nhóm chốt; nếu nộp lại đã ghi SHA và thời điểm mới

## Che thông tin cá nhân & bí mật

- Repo **public**: che mọi số điện thoại, địa chỉ, số tài khoản, khuôn mặt, tên người nhận trên ảnh **trước khi `git add`**. Xoá ở commit sau thì ảnh vẫn còn trong lịch sử git.
- Chạy `python src/prepare_images.py` để xoá EXIF/GPS.
- Không commit `.env`, token, API key, `.venv`, `outputs/`.
