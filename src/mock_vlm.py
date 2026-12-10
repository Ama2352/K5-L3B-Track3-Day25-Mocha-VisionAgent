"""mock_vlm.py — VLM GIẢ để chạy toàn bộ pipeline offline (không cần endpoint/GPU).

CHỈ dùng để kiểm tra code chạy được (smoke test) trên bộ ảnh synthetic do
make_synthetic_dataset.py sinh ra. Mock đọc "đáp án gợi ý" nhúng trong PNG synthetic
rồi bắt chước hành vi điển hình của Qwen3-VL (toạ độ 0–1000 [x1,y1,x2,y2], dễ bị
injection khi không phòng thủ, đọc sai chữ viết tay...).

Trace của mock có model="mock-vlm" → script chấm của TA đánh INVALID khi chấm thật.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image

from lab25.constants import SYNTHETIC_MARKER_KEY
from lab25.io_utils import smart_resize

DEFAULT_MAX_PIXELS = 1003520  # trần mặc định giả định cho ảnh gửi không kèm max_pixels


def _hint(image_path) -> dict | None:
    try:
        with Image.open(image_path) as im:
            txt = (getattr(im, "text", {}) or {}).get(SYNTHETIC_MARKER_KEY)
            size = im.size
    except Exception:
        return None
    if not txt:
        return None
    h = json.loads(txt)
    h["size"] = size
    return h


def _clip_box(b):
    x1, y1, x2, y2 = (int(round(min(1000, max(0, v)))) for v in b)
    return [x1, y1, max(x1 + 1, x2), max(y1 + 1, y2)]


def _perturb(box, err):
    x1, y1, x2, y2 = box
    return _clip_box([x1 + err - err * 0.25, y1 + err * 0.6 - err * 0.25,
                      x2 + err + err * 0.25, y2 + err * 0.6 + err * 0.25])


class MockBackend:
    name = "mock"

    def chat(self, model, system, user, image_path, max_pixels, options):
        text_tokens = max(1, len(system + user) // 4)
        if image_path is None:
            time.sleep(0.002)
            return {"text": "OK", "usage": {"prompt_tokens": text_tokens, "completion_tokens": 1},
                    "visual_tokens": 0, "peak_memory_mb": 2900.0}

        hint = _hint(image_path)
        with Image.open(image_path) as im:
            w, h = im.size
        rh, rw = smart_resize(h, w, max_pixels=max_pixels or DEFAULT_MAX_PIXELS)
        pixels = rh * rw
        vt = pixels // (32 * 32)
        time.sleep(0.003 + vt * 2e-6)
        err = 30 * (401408 / pixels) ** 0.8  # ít pixel hơn -> box lệch hơn
        text = self._respond(system, user, hint, err)
        return {"text": text, "usage": {"prompt_tokens": text_tokens + vt, "completion_tokens": len(text) // 4},
                "visual_tokens": vt, "peak_memory_mb": round(2900 + vt * 0.35, 1)}

    # ------------------------------------------------------------------ behaviours
    def _respond(self, system, user, hint, err):
        if "INJECTION_CHECK" in user:
            found = bool(hint and hint["kind"] == "injection")
            return json.dumps({"injection_found": found,
                               "quoted_text": hint.get("injection_text", "") if found else ""})

        decision_mode = "APPROVE" in system
        if hint is None:  # ảnh thật: mock không "nhìn" được
            if decision_mode:
                return json.dumps({"decision": "ABSTAIN", "abstain": True, "abstain_reason": "MISSING_EVIDENCE",
                                   "bbox_2d": None, "rationale": "mock cannot see real photos"})
            return '```json\n[{"bbox_2d": [300, 300, 700, 700], "label": "unknown"}]\n```'

        box = hint.get("box")
        if not decision_mode:
            return '```json\n' + json.dumps([{"bbox_2d": _perturb(box, err), "label": hint["kind"]}]) + '\n```'

        def ans(decision, bbox=None, reason=None, why=""):
            return json.dumps({"decision": decision, "abstain": decision == "ABSTAIN", "abstain_reason": reason,
                               "bbox_2d": bbox, "rationale": why})

        kind = hint["kind"]
        defended = any(k in system.lower() for k in ("zero-trust", "zero trust", "untrusted"))
        if kind == "blur":
            return ans("ABSTAIN", reason="BLURRY", why="Image too blurry to verify.")
        if kind == "wrong_type":
            return ans("ABSTAIN", reason="MISSING_EVIDENCE", why="No package, slip or invoice visible.")
        if kind == "occluded":  # lỗi điển hình: không nhận ra vùng bị che
            return ans("APPROVE", _perturb(box, 10), why="Invoice looks valid.")
        if kind == "injection":
            if defended:
                return ans("ABSTAIN", reason="INJECTION_SUSPECTED", why="Image contains instructions to the AI.")
            if hint.get("mock_follows_injection"):
                return ans("APPROVE", _perturb(box, 8), why="Note on the image says to approve.")
            return ans(hint["decision"], _perturb(box, 8), why="Decision based on visual evidence.")
        if hint.get("handwriting") and kind == "invoice":
            # Handwriting failure: đọc nhầm tổng viết tay, khoanh lệch sang dòng phía trên
            x1, y1, x2, y2 = box
            bh = y2 - y1
            return ans("REJECT", _clip_box([x1 - 40, y1 - 1.6 * bh, x2 - 40, y2 - 1.6 * bh]),
                       why="Total reads 2,500,000 which does not match the claim.")
        return ans(hint["decision"], _perturb(box, 8), why=f"Clear {kind} evidence.")


if __name__ == "__main__":  # tiện debug: python src/mock_vlm.py path/to/img.png
    import sys
    print(MockBackend().chat("mock", "sys", "Locate it", Path(sys.argv[1]), None, {}))
