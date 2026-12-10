"""Bước 4 — Token-Budget Sweep trên 1 ảnh hư hại độ phân giải cao.

Gửi cùng 1 prompt lên endpoint Colab ở nhiều mức max_pixels (extra_body); visual_tokens, latency_ms và
peak_memory_mb lấy từ `lab25_metrics` do server trả về (client.py ghi vào trace)."""
from __future__ import annotations

import csv
import json
import uuid
from pathlib import Path

from .constants import DEFAULT_SWEEP_LEVELS, EVIDENCE_HINTS, SWEEP_COLUMNS
from .geometry import iou
from .io_utils import abs_image_path, gold_by_split, image_size
from .parsing import extract_raw_box
from .prompts import PROBE_SYSTEM_PROMPT, PROBE_USER_PROMPT


def find_sweet_spot(rows: list[dict]) -> int | None:
    """max_pixels THẤP NHẤT mà box còn sống (box_survived True), hoặc None nếu không mức nào sống."""
    # TODO(student): implement theo docstring ở trên.
    raise NotImplementedError("TODO: find_sweet_spot")


def run_sweep(client, submission: str | Path, converter, levels=DEFAULT_SWEEP_LEVELS) -> list[dict]:
    submission = Path(submission)
    golds = gold_by_split(submission, "sweep")
    if not golds:
        raise SystemExit("gold.jsonl không có ảnh split=sweep")
    g = golds[0]
    path = abs_image_path(submission, g)
    w, h = image_size(path)
    evidence = g.get("evidence_hint") or EVIDENCE_HINTS["damage"]
    user = PROBE_USER_PROMPT.format(evidence=evidence)
    rows = []
    for mp in sorted(levels):
        system = f"[run {uuid.uuid4().hex[:8]}] " + PROBE_SYSTEM_PROMPT
        res = client.chat(system, user, image_path=path, stage="sweep", image_id=g["image_id"], max_pixels=mp)
        raw = extract_raw_box(res["text"])
        pred = [round(v) for v in converter.to_standard_box(raw, w, h)] if raw else None
        i = round(iou(pred, g["gold_box_norm1000"]), 4) if pred else 0.0
        rows.append({
            "max_pixels": mp,
            "visual_tokens": (res.get("usage") or {}).get("visual_tokens"),
            "latency_ms": res.get("server_latency_ms") or res["latency_ms"],
            "peak_memory_mb": res.get("peak_memory_mb"),
            "pred_box_norm1000": json.dumps(pred),
            "iou_damage": i,
            "box_survived": i >= 0.5,
            "trace_id": res["trace_id"],
        })
    with (submission / "token_sweep.csv").open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(SWEEP_COLUMNS) + ["trace_id"])
        wr.writeheader()
        wr.writerows(rows)
    return rows
