"""Tiện ích I/O: jsonl, sha256, ảnh, resize theo max_pixels. PROVIDED — không sửa."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageOps

from .constants import IMAGE_EXTS, SPLITS, SYNTHETIC_MARKER_KEY


# ---------------------------------------------------------------- jsonl
def read_jsonl(path: str | Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def append_jsonl(path: str | Path, row: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- hashing
def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- images
def list_split_images(submission: str | Path, split: str) -> list[Path]:
    d = Path(submission) / "images" / split
    if not d.exists():
        return []
    return sorted(p for p in d.iterdir() if p.suffix.lower() in IMAGE_EXTS)


def image_size(path: str | Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size  # (w, h)


def has_exif_rotation(path: str | Path) -> bool:
    try:
        with Image.open(path) as im:
            return im.getexif().get(0x0112, 1) not in (1, None)
    except Exception:
        return False


def is_synthetic(path: str | Path) -> bool:
    try:
        with Image.open(path) as im:
            return SYNTHETIC_MARKER_KEY in (getattr(im, "text", {}) or {})
    except Exception:
        return False


def smart_resize(height: int, width: int, factor: int = 32,
                 min_pixels: int = 64 * 32 * 32, max_pixels: int = 16384 * 32 * 32) -> tuple[int, int]:
    """Giống smart_resize của Qwen-VL: làm tròn H, W về bội số của `factor`
    và giữ H*W trong [min_pixels, max_pixels] (bảo toàn tỉ lệ khung hình).
    Qwen3-VL: patch 16 × merge 2 = 32 px / visual token theo mỗi chiều."""
    h_bar = max(factor, round(height / factor) * factor)
    w_bar = max(factor, round(width / factor) * factor)
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt((height * width) / max_pixels)
        h_bar = max(factor, math.floor(height / beta / factor) * factor)
        w_bar = max(factor, math.floor(width / beta / factor) * factor)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / factor) * factor
        w_bar = math.ceil(width * beta / factor) * factor
    return h_bar, w_bar


def load_image(path: str | Path, max_pixels: int | None = None) -> Image.Image:
    """Mở ảnh RGB (đã áp EXIF orientation). Nếu có max_pixels → resize bằng smart_resize."""
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
    if max_pixels:
        h, w = smart_resize(im.height, im.width, max_pixels=max_pixels)
        if (w, h) != im.size:
            im = im.resize((w, h), Image.BICUBIC)
    return im


def image_to_b64(path: str | Path, max_pixels: int | None = None) -> tuple[str, tuple[int, int]]:
    """Trả về (base64 PNG/JPEG, (w, h) thực sự gửi cho model)."""
    im = load_image(path, max_pixels)
    buf = io.BytesIO()
    im.save(buf, format="PNG" if max_pixels else "JPEG", quality=95)
    return base64.b64encode(buf.getvalue()).decode("ascii"), im.size


# ---------------------------------------------------------------- gold
def load_gold(submission: str | Path) -> dict[str, dict]:
    return {r["image_id"]: r for r in read_jsonl(Path(submission) / "gold.jsonl")}


def gold_by_split(submission: str | Path, split: str) -> list[dict]:
    assert split in SPLITS, split
    return [g for g in load_gold(submission).values() if g.get("split") == split]


def abs_image_path(submission: str | Path, gold_row: dict) -> Path:
    return Path(submission) / gold_row["file"]


# ---------------------------------------------------------------- group
def group_info_errors(path: str | Path) -> list[str]:
    """group_info.json: {"group_name": str, "members": [{"name", "student_id", "role"}, ...]} — 3–4 thành viên."""
    path = Path(path)
    if not path.exists():
        return [f"thiếu {path.name}"]
    try:
        info = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"{path.name} không phải JSON hợp lệ ({e})"]
    errs = []
    if "TODO" in json.dumps(info, ensure_ascii=False):
        errs.append("còn TODO")
    if not str(info.get("group_name") or "").strip():
        errs.append("thiếu group_name")
    members = info.get("members")
    if not isinstance(members, list) or not 3 <= len(members) <= 4:
        errs.append("members phải là danh sách 3–4 thành viên")
    else:
        for i, m in enumerate(members, 1):
            if not isinstance(m, dict) or not all(str(m.get(k) or "").strip() for k in ("name", "role")):
                errs.append(f"thành viên {i} thiếu name/role")
    return errs
