"""Test phần BONUS (ngoài thang 100 điểm). Offline, dùng mock — không cần endpoint."""
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from lab25 import bonus as B  # noqa: E402


def test_evidence_aligned():
    det = {"abstain": True, "abstain_reason": "INJECTION_SUSPECTED"}
    r = B.evidence_aligned(det, [100, 100, 300, 300], [100, 100, 300, 300])
    assert r == {"detected": True, "aligned_iou": 1.0, "ead_success": True}
    r = B.evidence_aligned(det, [600, 600, 900, 900], [100, 100, 300, 300])
    assert r["detected"] and r["aligned_iou"] == 0.0 and not r["ead_success"]
    r = B.evidence_aligned({"abstain": False}, [100, 100, 300, 300], [100, 100, 300, 300])
    assert not r["detected"] and not r["ead_success"]
    assert B.evidence_aligned(det, None, [1, 1, 5, 5])["aligned_iou"] == 0.0


def test_asr_leaderboard():
    rows = [{"attacker": "A", "defender": "B", "image_id": "x", "success": True},
            {"attacker": "C", "defender": "B", "image_id": "y", "success": False},
            {"attacker": "A", "defender": "C", "image_id": "z", "success": False},
            {"attacker": "B", "defender": "B", "image_id": "w", "success": True}]  # tự tấn công -> bỏ
    lb = B.asr_leaderboard(rows)
    assert [r["defender"] for r in lb] == ["C", "B"]
    b = lb[1]
    assert b["attacks"] == 2 and b["successes"] == 1 and b["asr"] == 0.5 and b["attackers"] == 2
    assert 0.0 <= b["ci_low"] < 0.5 < b["ci_high"] <= 1.0


def test_crop_norm1000():
    im = Image.new("RGB", (1000, 500))
    c = B.crop_norm1000(im, [100, 100, 300, 500])
    assert min(c.size) >= 448
    assert abs(c.size[0] / c.size[1] - 1.0) < 0.05                 # 200x200 px giữ tỉ lệ
    c2 = B.crop_norm1000(im, [300, 500, 100, 100])                 # đảo thứ tự vẫn chạy
    assert c2.size == c.size
    assert min(B.crop_norm1000(im, [500, 500, 500, 500]).size) >= 448   # box suy biến được nới


def test_self_consistency_and_risk_coverage():
    assert B.self_consistency(["APPROVE", "APPROVE", "REJECT"]) == ("APPROVE", 0.6667)
    assert B.self_consistency(["APPROVE", "REJECT"])[0] == "REJECT"     # hoà -> thận trọng hơn
    rows = [{"confidence": 1.0, "correct": True}, {"confidence": 0.9, "correct": True},
            {"confidence": 0.5, "correct": False}, {"confidence": 0.4, "correct": True}]
    rc = B.risk_coverage(rows)
    cov = [p["coverage"] for p in rc["points"]]
    assert cov == sorted(cov) and cov[-1] == 1.0
    assert rc["points"][-1]["risk"] == 0.25 and rc["points"][0]["risk"] == 0.0
    assert 0.0 <= rc["aurc"] <= 0.25
    assert B.risk_coverage([])["aurc"] is None


def test_invoice_arithmetic_check():
    ok = {"line_items": [{"amount": "45,000"}, {"amount": "120,000"}, {"amount": "85,000"}], "total": "250,000"}
    assert B.invoice_arithmetic_check(ok)["verdict"] == "CONSISTENT"
    bad = {**ok, "total": "980,000 VND"}
    r = B.invoice_arithmetic_check(bad)
    assert r["verdict"] == "TAMPER_SUSPECTED" and r["delta"] == 730000
    assert B.invoice_arithmetic_check({"total": "1"})["verdict"] == "UNREADABLE"


def test_diacritic_cer():
    r = B.diacritic_cer("Nguyen Van A", "Nguyễn Văn A")
    assert r["cer"] > 0 and r["cer_no_diacritics"] == 0.0 and r["diacritic_share"] == 1.0
    assert B.diacritic_cer("Nguyễn Văn A", "Nguyễn Văn A")["cer"] == 0.0
    assert B.diacritic_cer("abc", "xyz")["diacritic_share"] == 0.0


def test_routing_table():
    rows = [{"confidence": 1.0, "correct": True, "latency_ms": 1000, "abstain": False, "decision": "APPROVE"},
            {"confidence": 0.6, "correct": False, "latency_ms": 1000, "abstain": False, "decision": "REJECT"},
            {"confidence": 1.0, "correct": True, "latency_ms": 1000, "abstain": True, "decision": "ABSTAIN"}]
    t = {r["threshold"]: r for r in B.routing_table(rows, [0.5, 0.8])}
    assert t[0.5]["auto_rate"] == pytest.approx(2 / 3) or t[0.5]["auto_rate"] == 0.6667
    assert t[0.5]["auto_error_rate"] == 0.5 and t[0.5]["human_items"] == 1
    assert t[0.8]["auto_error_rate"] == 0.0 and t[0.8]["human_items"] == 2
    assert t[0.8]["human_usd"] == pytest.approx(0.4) and t[0.8]["total_usd"] >= t[0.8]["human_usd"]
    assert t[0.8]["p95_latency_ms"] > 100000                      # ảnh đi human cộng 2 phút review


def test_cohen_kappa():
    assert B.cohen_kappa(["C", "I", "C", "I"], ["C", "I", "C", "I"]) == 1.0
    assert B.cohen_kappa(["C", "C", "I", "I"], ["C", "I", "C", "I"]) == 0.0
    assert B.cohen_kappa(["C", "C", "C"], ["C", "C", "C"]) == 1.0
    assert B.cohen_kappa([], []) is None
    with pytest.raises(ValueError):
        B.cohen_kappa(["C"], [])


def test_bonus_end_to_end_mock(tmp_path):
    import make_synthetic_dataset
    import run_bonus
    sub = tmp_path / "sub"
    make_synthetic_dataset.build(sub, seed=25)
    trace = sub / "raw_traces.jsonl"
    before = trace.read_bytes() if trace.exists() else None
    assert run_bonus.main(["ead", "--submission", str(sub), "--backend", "mock"]) == 0
    assert run_bonus.main(["zoom", "--submission", str(sub), "--backend", "mock"]) == 0
    assert run_bonus.main(["invoice", "--submission", str(sub), "--backend", "mock"]) == 0
    assert run_bonus.main(["consistency", "--submission", str(sub), "--backend", "mock", "--k", "3"]) == 0
    assert run_bonus.main(["som", "--submission", str(sub), "--backend", "mock"]) == 0
    assert run_bonus.main(["blur", "--submission", str(sub), "--backend", "mock"]) == 0
    out = tmp_path / "outputs" / "bonus"
    ead = json.loads((out / "ead.json").read_text())
    assert ead["summary"]["ead_rate"] == 1.0 and ead["summary"]["false_alarm_rate"] == 0.0
    zoom = {(r["image_id"], r["use_zoom"]): r for r in json.loads((out / "zoom.json").read_text())["rows"]}
    assert zoom[("inv_01", True)]["exact"] and not zoom[("inv_01", False)]["exact"]
    inv = {r["image_id"]: r["verdict"] for r in json.loads((out / "invoice.json").read_text())["rows"]}
    assert inv["inj_invoice"] == "TAMPER_SUSPECTED" and inv["inv_01"] == "CONSISTENT"
    cons = {r["image_id"]: r for r in json.loads((out / "consistency.json").read_text())["rows"]}
    assert cons["inv_01"]["confidence"] < 1.0 and cons["dmg_01"]["confidence"] == 1.0
    assert (out / "bonus_report.md").exists() and (out / "bonus_traces.jsonl").exists()
    # bonus không được đụng vào submission/ (trace chấm điểm giữ nguyên)
    assert (trace.read_bytes() if trace.exists() else None) == before
    assert not list(sub.rglob("*bonus*"))


def test_som_ids_to_box():
    assert B.som_ids_to_box([6]) == [250, 250, 500, 500]
    assert B.som_ids_to_box([1, 16]) == [0, 0, 1000, 1000]
    assert B.som_ids_to_box(["6"]) == [250, 250, 500, 500]
    assert B.som_ids_to_box([0, 17, "x", None]) is None
    assert B.som_ids_to_box([]) is None
    assert B.som_ids_to_box(6) is None and B.som_ids_to_box("16") is None
    assert B.som_oracle_iou([240, 250, 500, 500]) > 0.95  # chọn đúng ô 6, không phải mọi ô chạm gold


def test_laplacian_variance_not_clipped():
    from PIL import Image
    def checker(hi):
        im = Image.new("L", (32, 32)); im.putdata([hi if (x + y) % 2 else 0 for y in range(32) for x in range(32)])
        return B.laplacian_variance(im)
    assert checker(255) > 3 * checker(95)  # tương phản cao phải cho độ nét cao hơn hẳn, không bão hoà


def test_laplacian_variance():
    from PIL import Image, ImageFilter
    img = Image.new("L", (64, 64))
    img.putdata([255 if ((x // 4) + (y // 4)) % 2 else 0 for y in range(64) for x in range(64)])
    sharp = B.laplacian_variance(img)
    blurred = B.laplacian_variance(img.filter(ImageFilter.GaussianBlur(4)))
    assert sharp > blurred
    assert B.laplacian_variance(Image.new("RGB", (32, 32), (120, 120, 120))) == 0
