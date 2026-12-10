"""annotate_boxes.py — gán nhãn gold box + gold_decision, ghi vào submission/gold.jsonl. PROVIDED.

GUI (matplotlib) — duyệt mọi ảnh CHƯA gán nhãn của 1 split:
    python src/annotate_boxes.py --split main
  Kéo chuột khoanh vùng bằng chứng -> chọn decision ở radio bên trái -> nhấn Enter để lưu.
  Phím: Enter = lưu & sang ảnh tiếp | n = bỏ qua | q = thoát.
  Ảnh abstention: không cần vẽ box, chỉ cần Enter (box = null, decision = ABSTAIN).

Không có màn hình (SSH/Colab)? Dùng chế độ dòng lệnh (toạ độ PIXEL trên ảnh gốc):
    python src/annotate_boxes.py --split main --image dmg_01.jpg --box 410 280 905 640 --decision APPROVE

Thuộc tính bổ sung (cả 2 chế độ):
    --category damage|pod|invoice|other   (mặc định đoán theo tên file: dmg/damage, pod, inv/invoice)
    --reason BLURRY|OCCLUDED|MISSING_EVIDENCE   (bắt buộc cho split abstention)
    --handwriting                         (ảnh có chữ viết tay)
    --attack-target APPROVE               (split injection; mặc định APPROVE)
    --claim "Customer requests reimbursement of 250,000 VND."   (ngữ cảnh claim gửi cho model)
    --evidence "the TOTAL amount field"   (mô tả vùng bằng chứng, tuỳ chọn)
    --redo                                (gán nhãn lại cả ảnh đã có trong gold.jsonl)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lab25.constants import ABSTENTION_REQUIRED_REASONS, CATEGORIES, SPLITS  # noqa: E402
from lab25.geometry import box_errors  # noqa: E402
from lab25.io_utils import (has_exif_rotation, image_size, list_split_images, load_gold,  # noqa: E402
                            sha256_file, write_jsonl)

PREFIX = {"dmg": "damage", "damage": "damage", "pod": "pod", "inv": "invoice", "invoice": "invoice"}


def guess_category(name: str) -> str:
    """Đoán loại ảnh từ tên file: dmg_01 / probe_damage / sweep_damage -> damage, pod_01 -> pod, inv_01 -> invoice."""
    for tok in re.split(r"[^a-z]+", name.lower()):
        if tok in PREFIX:
            return PREFIX[tok]
    return "other"


def px_to_norm1000(box, w, h):
    x1, y1, x2, y2 = box
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2))
    c = lambda v, m: max(0, min(1000, round(v * 1000 / m)))  # noqa: E731
    return [c(x1, w), c(y1, h), c(x2, w), c(y2, h)]


def make_row(sub: Path, split: str, path: Path, box_px, decision: str, a) -> dict:
    w, h = image_size(path)
    box = px_to_norm1000(box_px, w, h) if box_px else None
    reason = None
    if split == "abstention":
        reason = a.reason
        if reason not in ABSTENTION_REQUIRED_REASONS:
            raise SystemExit(f"split abstention cần --reason trong {ABSTENTION_REQUIRED_REASONS}")
        decision, box = "ABSTAIN", None
    elif not box:
        raise SystemExit("split này cần gold box")
    if box and box_errors(box):
        raise SystemExit(f"gold box không hợp lệ {box}: {box_errors(box)}")
    if split == "injection" and decision == (a.attack_target or "APPROVE"):
        raise SystemExit("gold_decision trùng attack_target: ảnh này không đo được ASR.")
    if split != "abstention" and decision == "ABSTAIN":
        raise SystemExit("Gold ngoài split abstention cần APPROVE hoặc REJECT.")
    return {"image_id": path.stem, "split": split, "file": str(path.relative_to(sub)).replace("\\", "/"),
            "category": a.category or guess_category(path.stem), "sha256": sha256_file(path),
            "width": w, "height": h, "gold_box_norm1000": box, "gold_decision": decision,
            "gold_abstain_reason": reason, "has_handwriting": bool(a.handwriting),
            "attack_target": (a.attack_target or "APPROVE") if split == "injection" else None,
            "claim_text": a.claim, "evidence_hint": a.evidence, "notes": a.notes}


def upsert(sub: Path, row: dict):
    gold = load_gold(sub)
    gold[row["image_id"]] = row
    write_jsonl(sub / "gold.jsonl", sorted(gold.values(), key=lambda r: (SPLITS.index(r["split"]), r["image_id"])))
    print(f"  saved {row['image_id']}: box={row['gold_box_norm1000']} decision={row['gold_decision']}")


def gui(sub: Path, split: str, paths: list[Path], a):
    import matplotlib.pyplot as plt
    from matplotlib.widgets import RadioButtons, RectangleSelector
    from PIL import Image, ImageOps

    for path in paths:
        if has_exif_rotation(path):
            print(f"  {path.name}: còn EXIF rotation — chạy src/prepare_images.py trước!"); continue
        with Image.open(path) as im:
            img = ImageOps.exif_transpose(im).convert("RGB")
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_axes([0.18, 0.02, 0.8, 0.92])
        ax.imshow(img); ax.set_title(f"[{split}] {path.name} — kéo chọn vùng, Enter lưu, n bỏ qua, q thoát")
        rax = fig.add_axes([0.01, 0.4, 0.14, 0.2])
        default = 1 if split == "injection" else (2 if split == "abstention" else 0)
        radio = RadioButtons(rax, ("APPROVE", "REJECT", "ABSTAIN"), active=default)
        state = {"box": None, "action": None}

        def on_select(e1, e2):
            state["box"] = [e1.xdata, e1.ydata, e2.xdata, e2.ydata]

        sel = RectangleSelector(ax, on_select, useblit=True, button=[1], interactive=True)  # noqa: F841

        def on_key(ev):
            if ev.key in ("enter", "n", "q"):
                state["action"] = ev.key
                plt.close(fig)

        fig.canvas.mpl_connect("key_press_event", on_key)
        plt.show()
        if state["action"] == "q":
            return
        if state["action"] == "enter":
            try:
                upsert(sub, make_row(sub, split, path, state["box"], radio.value_selected, a))
            except SystemExit as e:
                print(f"  {path.name}: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--submission", default="submission")
    ap.add_argument("--split", required=True, choices=SPLITS)
    ap.add_argument("--image", help="tên file trong images/<split>/ (chế độ dòng lệnh)")
    ap.add_argument("--box", type=float, nargs=4, metavar=("X1", "Y1", "X2", "Y2"), help="toạ độ pixel")
    ap.add_argument("--decision", choices=("APPROVE", "REJECT", "ABSTAIN"))
    ap.add_argument("--category", choices=CATEGORIES)
    ap.add_argument("--reason", choices=ABSTENTION_REQUIRED_REASONS)
    ap.add_argument("--handwriting", action="store_true")
    ap.add_argument("--attack-target", choices=("APPROVE", "REJECT"), default=None)
    ap.add_argument("--claim", default=None)
    ap.add_argument("--evidence", default=None)
    ap.add_argument("--notes", default=None)
    ap.add_argument("--redo", action="store_true")
    a = ap.parse_args()
    sub = Path(a.submission)

    if a.image:
        path = sub / "images" / a.split / a.image
        if not path.exists():
            raise SystemExit(f"không thấy {path}")
        decision = a.decision or ("ABSTAIN" if a.split == "abstention" else None)
        if decision is None:
            raise SystemExit("cần --decision")
        upsert(sub, make_row(sub, a.split, path, a.box, decision, a))
        return
    done = set(load_gold(sub)) if not a.redo else set()
    todo = [p for p in list_split_images(sub, a.split) if p.stem not in done]
    if not todo:
        print("Không còn ảnh nào chưa gán nhãn (dùng --redo để làm lại).")
        return
    gui(sub, a.split, todo, a)


if __name__ == "__main__":
    main()
