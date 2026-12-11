"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Điền 2 hằng số theo KẾT QUẢ convention_probe.json (đừng đoán!), rồi hoàn thiện to_standard_box.
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

# Quy ước tạm thời; cập nhật theo convention_probe.json sau khi đo endpoint thật.
INFERRED_SCALE = "norm1000"
INFERRED_ORDER = "xyxy"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    scale, order = INFERRED_SCALE, INFERRED_ORDER
    if order == "yxyx":
        y1, x1, y2, x2 = map(float, raw_box)
    elif order == "xyxy":
        x1, y1, x2, y2 = map(float, raw_box)
    else:
        raise ValueError(f"Unknown box order: {order}")

    if scale == "absolute_pixels":
        x_factor, y_factor = 1000 / img_w, 1000 / img_h
    elif scale == "relative01":
        x_factor = y_factor = 1000
    elif scale == "norm1000":
        x_factor = y_factor = 1
    else:
        raise ValueError(f"Unknown box scale: {scale}")

    x1, x2 = sorted((x1 * x_factor, x2 * x_factor))
    y1, y2 = sorted((y1 * y_factor, y2 * y_factor))
    return [round(max(0.0, min(v, 1000.0)), 1) for v in (x1, y1, x2, y2)]
