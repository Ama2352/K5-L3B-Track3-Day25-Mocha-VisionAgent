"""prepare_images.py — chuẩn hoá ảnh trước khi gán nhãn. CHẠY TRƯỚC annotate_boxes.py.

    python src/prepare_images.py --submission submission

Với mọi ảnh trong submission/images/<split>/:
  * xoay theo EXIF orientation rồi XOÁ toàn bộ EXIF (GPS, model máy... -> bảo vệ PII);
  * thu nhỏ nếu cạnh dài > --max-side (mặc định 2048; ảnh split sweep giữ tới 4096);
  * lưu lại JPEG chất lượng 92 (PNG giữ nguyên PNG).
Lý do: model và công cụ gán nhãn phải nhìn CÙNG một ảnh, nếu không gold box sẽ lệch/xoay.
Lưu ý: chạy lại sau khi gán nhãn sẽ đổi sha256 -> phải gán nhãn lại.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab25.constants import SPLITS  # noqa: E402
from lab25.io_utils import list_split_images  # noqa: E402


def prepare(path: Path, max_side: int) -> str:
    with Image.open(path) as im:
        exif = im.getexif()
        rotated = exif.get(0x0112, 1) not in (1, None)
        has_exif = len(exif) > 0
        im = ImageOps.exif_transpose(im)
        big = max(im.size) > max_side
        if not (rotated or has_exif or big):
            return "unchanged"
        im = im.convert("RGB")
        if big:
            im.thumbnail((max_side, max_side), Image.LANCZOS)
        fmt = "PNG" if path.suffix.lower() == ".png" else "JPEG"
        out = path if fmt == "PNG" or path.suffix.lower() in (".jpg", ".jpeg") else path.with_suffix(".jpg")
        im.save(out, format=fmt, **({"quality": 92} if fmt == "JPEG" else {}))
        if out != path:
            path.unlink()
        return f"fixed ({'rotated ' if rotated else ''}{'exif-stripped ' if has_exif else ''}{'resized' if big else ''})"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--submission", default="submission")
    ap.add_argument("--max-side", type=int, default=2048)
    a = ap.parse_args()
    for split in SPLITS:
        for p in list_split_images(a.submission, split):
            print(f"{split:<11} {p.name:<30} {prepare(p, 4096 if split == 'sweep' else a.max_side)}")
    print("Nhớ: che mờ SĐT / địa chỉ / số tài khoản trên hoá đơn & POD trước khi gán nhãn.")
