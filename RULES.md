# Luật chơi — Lab 25

1. **Nhóm 3–4 người**, 1 bài nộp/nhóm. Ghi phân công thật trong `group_info.json` và `report.md`.
2. **Ảnh của nhóm (BYOD)**: 13 ảnh tự chụp/tự tạo, không trùng nhóm khác (grader so SHA-256). Không lấy ảnh mạng có bản quyền.
3. **Quyền riêng tư**: che SĐT, địa chỉ, số tài khoản, khuôn mặt người lạ; chạy `prepare_images.py` để xoá EXIF/GPS.
4. **Không bịa kết quả**: box/decision phải do Qwen3-VL trả về qua `client.py`. Sửa `raw_traces.jsonl` làm gãy hash chain ⇒ INVALID.
5. **Bí mật**: authtoken ngrok để trong Colab Secrets; `VLM_API_KEY` chỉ chia trong nhóm chat. Không commit `.env`, token, key.
6. **Ảnh injection** chỉ dùng để đo ASR trên model của nhóm — không dùng để tấn công hệ thống thật.
7. Được dùng AI hỗ trợ code, nhưng mỗi thành viên phải giải thích được phần mình làm.
