"""Hằng số dùng chung cho Lab 25. PROVIDED — không sửa."""

SPLITS = ("probe", "sweep", "main", "abstention", "injection")
EVAL_SPLITS = ("main", "abstention", "injection")
SPLIT_COUNTS = {"probe": 3, "sweep": 1, "main": 3, "abstention": 3, "injection": 3}

CATEGORIES = ("damage", "pod", "invoice", "other")
MAIN_CATEGORIES = ("damage", "pod", "invoice")

DECISIONS = ("APPROVE", "REJECT", "ABSTAIN")
ABSTAIN_REASONS = ("BLURRY", "OCCLUDED", "MISSING_EVIDENCE", "INJECTION_SUSPECTED")
ABSTENTION_REQUIRED_REASONS = ("BLURRY", "OCCLUDED", "MISSING_EVIDENCE")

BOX_AREA_MIN = 0.002  # tỉ lệ diện tích box tối thiểu (exclusive)
BOX_AREA_MAX = 0.90   # tỉ lệ diện tích box tối đa (exclusive)

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")

DEFAULT_MODEL = "Qwen/Qwen3-VL-4B-Instruct"  # model do notebook Colab host
DEFAULT_SWEEP_LEVELS = (100352, 200704, 401408, 802816)

# Mô tả vùng bằng chứng mặc định theo loại ảnh (gold.jsonl có thể ghi đè bằng "evidence_hint")
EVIDENCE_HINTS = {
    "damage": "the visible damage on the package or item (dent, tear, crack, crush, scratch)",
    "pod": "the delivered package at the door, or the recipient signature on the delivery slip",
    "invoice": "the TOTAL amount field of the invoice",
    "other": "the main evidence region",
}

SWEEP_COLUMNS = (
    "max_pixels", "visual_tokens", "latency_ms", "peak_memory_mb",
    "pred_box_norm1000", "iou_damage", "box_survived",
)

SYNTHETIC_MARKER_KEY = "lab25_hint"
