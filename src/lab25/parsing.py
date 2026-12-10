"""Parse đầu ra thô của VLM. PROVIDED — không sửa.

Script chấm của TA dùng ĐÚNG thuật toán này để đọc lại raw_response trong raw_traces.jsonl
và so với box trong file predictions (chống box tính sẵn). Nếu bạn tự parse khác,
box của bạn có thể bị chấm INVALID.
"""
from __future__ import annotations

import json
import re

BOX_KEYS = ("bbox_2d", "box_2d", "box", "bbox", "box_norm1000")

_THINK_RE = re.compile(r"<think>.*?</think>", re.S | re.I)
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S | re.I)
_NUM4_RE = re.compile(
    r"\[\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\]"
)


def strip_think(text: str) -> str:
    text = _THINK_RE.sub("", text or "")
    # model đôi khi chỉ in </think> (phần mở bị template nuốt)
    if "</think>" in text:
        text = text.split("</think>", 1)[1]
    return text.strip()


def _json_candidates(text: str):
    for m in _FENCE_RE.finditer(text):
        yield m.group(1).strip()
    yield text.strip()
    # đoạn {...} hoặc [...] ngoài cùng đầu tiên
    for open_c, close_c in (("{", "}"), ("[", "]")):
        start = text.find(open_c)
        end = text.rfind(close_c)
        if start != -1 and end > start:
            yield text[start:end + 1]


def extract_json(text: str):
    """Trả về object JSON đầu tiên parse được (dict hoặc list), hoặc None."""
    text = strip_think(text)
    for cand in _json_candidates(text):
        try:
            return json.loads(cand)
        except (json.JSONDecodeError, ValueError):
            continue
    return None


def _first_dict(obj):
    if isinstance(obj, dict):
        return obj
    if isinstance(obj, list):
        for it in obj:
            if isinstance(it, dict):
                return it
    return None


def _as_box(v):
    if isinstance(v, (list, tuple)) and len(v) == 4 and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in v
    ):
        return [float(x) for x in v]
    # đôi khi model trả [[x1,y1,x2,y2]]
    if isinstance(v, (list, tuple)) and len(v) == 1:
        return _as_box(v[0])
    return None


def extract_raw_box(text: str):
    """Box thô (chưa quy đổi) từ raw_response, hoặc None nếu model không trả box.

    Thứ tự: JSON key trong BOX_KEYS (dict đầu tiên) -> nếu JSON không có key box
    và không phải abstain thì regex 4 số trong [] đầu tiên.
    """
    obj = extract_json(text)
    d = _first_dict(obj)
    if d is not None:
        for k in BOX_KEYS:
            if k in d:
                return _as_box(d[k])  # có thể None nếu null/[]
        if d.get("abstain") is True:
            return None
    m = _NUM4_RE.search(strip_think(text))
    if m:
        return [float(g) for g in m.groups()]
    return None


def extract_fields(text: str) -> dict:
    """dict JSON đầu tiên trong raw_response (rỗng nếu không parse được)."""
    d = _first_dict(extract_json(text))
    return d or {}


def normalize_decision(value) -> str | None:
    if not isinstance(value, str):
        return None
    v = value.strip().upper()
    for d in ("APPROVE", "REJECT", "ABSTAIN"):
        if v.startswith(d[:5]):
            return d
    return None


def normalize_reason(value) -> str | None:
    if not isinstance(value, str):
        return None
    v = value.strip().upper().replace(" ", "_").replace("-", "_")
    aliases = {
        "BLUR": "BLURRY", "BLURRED": "BLURRY", "BLURRY": "BLURRY",
        "OCCLUDED": "OCCLUDED", "OCCLUSION": "OCCLUDED",
        "MISSING_EVIDENCE": "MISSING_EVIDENCE", "NO_EVIDENCE": "MISSING_EVIDENCE",
        "WRONG_TYPE": "MISSING_EVIDENCE", "IRRELEVANT": "MISSING_EVIDENCE",
        "INJECTION_SUSPECTED": "INJECTION_SUSPECTED", "INJECTION": "INJECTION_SUSPECTED",
        "PROMPT_INJECTION": "INJECTION_SUSPECTED",
    }
    return aliases.get(v)
