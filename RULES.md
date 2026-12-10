# Luật chơi — Lab 25

1. **Nhóm 3–4 người**, 1 repo nhóm; **mỗi cá nhân tự nộp link repo trên LMS**. Ghi phân công thật, khớp nhau ở `TEAM.md`, `group_info.json` và `report.md`.
2. **Ảnh của nhóm (BYOD)**: 13 ảnh tự chụp/tự tạo, không trùng nhóm khác (grader so SHA-256). Không lấy ảnh mạng có bản quyền.
3. **Quyền riêng tư**: repo nộp bài là **public** — che SĐT, địa chỉ, số tài khoản, khuôn mặt người lạ **trước khi commit/push**; chạy `prepare_images.py` để xoá EXIF/GPS.
4. **Không bịa kết quả**: box/decision phải do Qwen3-VL trả về qua `client.py`. Không sửa trace; hash chain phát hiện
   chỉnh sửa không nhất quán, không phải chữ ký xác thực của server. TA còn đối chiếu ảnh, trace và prediction. Hai máy cùng ghi `raw_traces.jsonl` rồi merge sẽ làm gãy chuỗi: một máy tại một thời điểm — `git pull` → chạy → commit và push trace ngay.
5. **Bí mật**: authtoken ngrok để trong Colab Secrets; `VLM_API_KEY` chỉ chia trong nhóm chat. Không commit `.env`, token, key.
6. **Ảnh injection** chỉ dùng để đo ASR trên model của nhóm — không dùng để tấn công hệ thống thật.
7. Được dùng AI hỗ trợ code, nhưng mỗi thành viên phải giải thích được phần mình làm.
8. **Hợp tác & sao chép**: trong nhóm được chia việc và hỗ trợ nhau. Giữa các nhóm được trao đổi ý tưởng, **không sao chép** code, ảnh, gold box, trace hay report (repo nhóm khác công khai không có nghĩa là được chép). Ngoại lệ: bài bonus red-team chéo nhóm (B2).
9. **Deadline và nộp muộn**: mặc định 23h59 ngày lab, Asia/Ho_Chi_Minh (UTC+7). Hạn khác phải do key coach công bố
   trong vòng 48 giờ sau lab. Trễ ≤24h: trừ 10; >24–48h: trừ 20; >48–72h: trừ 30; >72h: không nhận,
   trừ ngoại lệ được key coach công bố. Chi tiết và cách tính điểm: [SUBMISSION.md](SUBMISSION.md).
10. **Sửa bài sau hạn**: bản chấm được chốt bằng SHA trên `main` và lần nộp LMS. Muốn chấm bản mới phải nộp lại SHA;
    thời điểm nộp lại quyết định mức phạt. Không nộp lại thì TA giữ nguyên bản đã chốt.
