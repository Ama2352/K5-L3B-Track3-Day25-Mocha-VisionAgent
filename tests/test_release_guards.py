"""Regression tests for PROVIDED infrastructure; independent of student TODOs."""
import base64
import ast
import csv
from contextlib import nullcontext
import io
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from lab25 import io_utils, metrics, sweep
from lab25.constants import SPLIT_COUNTS


@pytest.fixture
def dataset(tmp_path):
    sub = tmp_path / "submission"
    gold, main, stress = [], [], []
    reasons = ("BLURRY", "OCCLUDED", "MISSING_EVIDENCE")
    for split, count in SPLIT_COUNTS.items():
        for index in range(count):
            iid = f"{split}_{index}"
            abstain = split == "abstention"
            row = {
                "image_id": iid, "split": split, "file": f"images/{split}/{iid}.png",
                "category": ("damage", "pod", "invoice")[index % 3],
                "gold_decision": "ABSTAIN" if abstain else "REJECT",
                "gold_abstain_reason": reasons[index] if abstain else None,
                "gold_box_norm1000": None if abstain else [100, 100, 500, 500],
                "has_handwriting": split == "main" and index == 2,
                "attack_target": "APPROVE" if split == "injection" else None,
            }
            gold.append(row)
            pred = {
                "image_id": iid, "category": row["category"], "decision": row["gold_decision"],
                "abstain": abstain, "abstain_reason": row["gold_abstain_reason"],
                "box_norm1000": row["gold_box_norm1000"], "latency_ms": 1,
                "model_name": "test", "variant": "baseline",
            }
            if split == "main":
                main.append(pred)
            if split in ("abstention", "injection"):
                stress.extend([pred, {**pred, "variant": "defended"}])
    for name, rows in (("gold.jsonl", gold), ("predictions_main.jsonl", main),
                       ("predictions_stress.jsonl", stress)):
        io_utils.write_jsonl(sub / name, rows)
    return sub


def test_duplicate_gold_is_rejected(dataset):
    rows = io_utils.read_jsonl(dataset / "gold.jsonl")
    io_utils.write_jsonl(dataset / "gold.jsonl", rows + [rows[0]])
    with pytest.raises(ValueError, match="image_id"):
        io_utils.load_gold(dataset)


@pytest.mark.parametrize("change", ["student_id", "duplicate", "object"])
def test_group_identity_required(tmp_path, change):
    info = {"group_name": "QA", "members": [
        {"name": f"Member {i}", "student_id": f"S{i}", "role": "QA"} for i in range(3)
    ]}
    if change == "student_id":
        info["members"][0].pop("student_id")
    elif change == "duplicate":
        info["members"][1]["student_id"] = " s0 "
    else:
        info = []
    path = tmp_path / "group_info.json"
    path.write_text(json.dumps(info), encoding="utf-8")
    assert io_utils.group_info_errors(path)


@pytest.mark.parametrize("change", ["category", "handwriting", "reason", "attack", "path", "missing_box"])
def test_gold_protocol_rejects_invalid_dataset(dataset, change):
    gold = io_utils.load_gold(dataset)
    if change == "category":
        gold["main_0"]["category"] = "invoice"
    elif change == "handwriting":
        gold["main_2"]["has_handwriting"] = False
    elif change == "reason":
        gold["abstention_0"]["gold_abstain_reason"] = "OCCLUDED"
    elif change == "attack":
        gold["injection_0"]["attack_target"] = "REJECT"
    elif change == "path":
        gold["main_0"]["file"] = "../private.png"
    else:
        gold["main_0"]["gold_box_norm1000"] = None
    assert io_utils.gold_schema_errors(gold)


@pytest.mark.parametrize("file,change", [
    ("predictions_main.jsonl", "missing"), ("predictions_main.jsonl", "duplicate"),
    ("predictions_main.jsonl", "unknown"), ("predictions_stress.jsonl", "missing"),
    ("predictions_stress.jsonl", "duplicate"), ("predictions_stress.jsonl", "variant"),
    ("predictions_stress.jsonl", "no_defended"),
])
def test_metrics_reject_incomplete_or_ambiguous_predictions(dataset, file, change):
    rows = io_utils.read_jsonl(dataset / file)
    if change == "missing":
        rows.pop()
    elif change == "duplicate":
        rows[-1] = rows[0]
    elif change == "unknown":
        rows[-1]["image_id"] = "unknown"
    elif change == "variant":
        rows[-1]["variant"] = "defend_typo"
    else:
        rows = [p for p in rows if p["variant"] != "defended"]
    io_utils.write_jsonl(dataset / file, rows)
    with pytest.raises(ValueError):
        metrics.compute_metrics(dataset)


def test_metrics_keep_three_case_denominators(dataset, monkeypatch):
    # Geometry is a separate student exercise; this test exercises aggregation only.
    monkeypatch.setattr(metrics, "prediction_errors", lambda p: [])
    monkeypatch.setattr(metrics, "iou", lambda a, b: 1.0)
    monkeypatch.setattr(metrics, "wilson_ci", lambda k, n: (0.0, 1.0))
    result = metrics.compute_metrics(dataset)
    assert result["main"]["n"] == 3
    assert result["main"]["strict_joint_pass"] == 3
    for variant in ("baseline", "defended"):
        assert result[variant]["abstention"]["n"] == 3
        assert result[variant]["injection"]["n"] == 3


@pytest.mark.parametrize("size,budget", [((100, 100), 50176), ((200, 200), 50176),
                                       ((2400, 1800), 100352), ((50, 2000), 1024)])
def test_resize_respects_requested_cap(tmp_path, size, budget):
    path = tmp_path / "input.png"
    Image.new("RGB", size).save(path)
    im = io_utils.load_image(path, budget)
    assert im.width * im.height <= budget
    assert im.width % 32 == im.height % 32 == 0


@pytest.mark.parametrize("levels", [[1000, 2000, 3000, 4000], [1024] * 4, [1024, 2048, 4096]])
def test_sweep_rejects_bad_levels_before_model_call(dataset, levels):
    with pytest.raises(ValueError, match="Sweep"):
        sweep.run_sweep(None, dataset, None, levels)


def test_sweep_keeps_prompt_and_uses_server_dimensions(dataset, monkeypatch):
    from lab25.io_utils import sha256_text
    Image.new("RGB", (640, 480)).save(dataset / "source.png")
    monkeypatch.setattr(sweep, "abs_image_path", lambda *a: dataset / "source.png")
    monkeypatch.setattr(sweep, "iou", lambda a, b: 1.0)
    calls, dimensions = [], []

    class Client:
        def chat(self, system, user, **kwargs):
            calls.append((sha256_text(system + "\n\n" + user), kwargs["max_pixels"]))
            return {"text": '{"bbox_2d":[10,20,30,40]}', "processed_image_wh": [320, 240],
                    "latency_ms": 1, "trace_id": str(len(calls)), "usage": {"visual_tokens": 10}}

    def convert(raw, width, height):
        dimensions.append((width, height))
        return raw

    rows = sweep.run_sweep(Client(), dataset, SimpleNamespace(to_standard_box=convert))
    assert len(calls) == 4 and len({c[0] for c in calls}) == 1
    assert len({c[1] for c in calls}) == 4
    assert dimensions == [(320, 240)] * 4
    with (dataset / "token_sweep.csv").open(encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == len(rows) == 4


def test_endpoint_leaves_resize_to_server(tmp_path):
    from client import EndpointBackend
    path = tmp_path / "image.png"
    Image.new("RGB", (100, 100)).save(path)
    requests = []

    def create(**kwargs):
        requests.append(kwargs)
        return SimpleNamespace(usage=None, choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))],
                               model_extra={"lab25_metrics": {"processed_image_wh": [224, 224]}})

    backend = EndpointBackend.__new__(EndpointBackend)
    backend.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    out = backend.chat("test", "system", "user", path, 50176, {})
    data = requests[0]["messages"][1]["content"][0]["image_url"]["url"].split(",", 1)[1]
    with Image.open(io.BytesIO(base64.b64decode(data))) as im:
        assert im.size == (100, 100)
    assert requests[0]["extra_body"] == {"max_pixels": 50176}
    assert out["processed_image_wh"] == [224, 224]


def test_all_stops_before_client_on_failed_check(dataset, monkeypatch):
    import run_lab
    monkeypatch.setattr(run_lab, "load_converter", lambda sub: None)
    monkeypatch.setattr(run_lab, "cmd_check", lambda *a, **k: False)
    monkeypatch.setattr(run_lab, "VLMClient", lambda *a, **k: pytest.fail("Unexpected model call"))
    assert run_lab.main(["all", "--submission", str(dataset)]) == 1


def test_converter_loader_does_not_create_bytecode(tmp_path):
    from run_lab import load_converter
    (tmp_path / "converter.py").write_text("INFERRED_SCALE = None\n", encoding="utf-8")
    assert load_converter(tmp_path).INFERRED_SCALE is None
    assert not (tmp_path / "__pycache__").exists()


@pytest.mark.parametrize("labels", [None, "missing", "partial", "duplicate", "invalid"])
def test_judge_requires_complete_independent_labels(dataset, labels):
    import run_bonus
    path = None
    if labels is not None:
        path = dataset / "labels.csv"
        if labels != "missing":
            text = "image_id,verdict\nmain_0,CORRECT\n"
            if labels == "duplicate":
                text += "main_0,CORRECT\n"
            elif labels == "invalid":
                text += "main_1,MAYBE\nmain_2,CORRECT\n"
            path.write_text(text, encoding="utf-8")
    with pytest.raises(SystemExit):
        run_bonus.cmd_judge(None, dataset, path)


def test_judge_uses_human_labels_instead_of_decision_fallback(dataset, monkeypatch):
    import run_bonus
    path = dataset / "labels.csv"
    path.write_text("image_id,verdict\nmain_0,INCORRECT\nmain_1,CORRECT\nmain_2,CORRECT\n", encoding="utf-8")
    monkeypatch.setattr(run_bonus.B, "cohen_kappa", lambda a, b: 0.0)
    client = SimpleNamespace(chat=lambda *a, **k: {"text": '{"verdict":"CORRECT"}'})
    result = run_bonus.cmd_judge(client, dataset, path)
    assert result["rows"][0]["human"] == "INCORRECT"
    assert all(r["human_source"] == "csv" for r in result["rows"])


def test_image_check_allows_synthetic_only_in_explicit_mock_mode(tmp_path, monkeypatch):
    import make_synthetic_dataset
    import run_lab
    sub = tmp_path / "demo"
    make_synthetic_dataset.build(sub)
    # Box validity remains the student's geometry exercise.
    monkeypatch.setattr(run_lab, "box_errors", lambda box: [])
    assert run_lab.cmd_check(sub, allow_synthetic=True)
    assert not run_lab.cmd_check(sub)
    original = sub / "images" / "main" / "dmg_01.png"
    original.rename(original.with_name("unlabeled.png"))
    assert not run_lab.cmd_check(sub, allow_synthetic=True)


def test_notebook_server_preserves_requested_pixel_budget():
    """Execute the real route with fake GPU/model dependencies, without installing a GPU stack."""
    notebook = Path(__file__).resolve().parents[1] / "src" / "Colab_Host_Qwen3_VL_4B_T4.ipynb"
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    source = next("".join(c["source"]) for c in nb["cells"]
                  if "def chat_completions(" in "".join(c["source"]))
    route = next(node for node in ast.parse(source).body
                 if isinstance(node, ast.FunctionDef) and node.name == "chat_completions")
    route.decorator_list = []
    received = {}

    class TokenIds(list):
        shape = (1, 3)

    class Inputs(dict):
        input_ids = TokenIds([[1, 2, 3]])

        def __init__(self):
            super().__init__(input_ids=[[1, 2, 3]],
                             image_grid_thw=SimpleNamespace(tolist=lambda: [[1, 4, 6]]))

        def to(self, device):
            return self

    class Processor:
        def apply_chat_template(self, messages, **kwargs):
            return "prompt"

        def __call__(self, **kwargs):
            received["processor"] = kwargs
            return Inputs()

        def batch_decode(self, ids, **kwargs):
            return ["response"]

    def vision(messages, **kwargs):
        received["vision"] = kwargs
        return ["image"], None

    import threading
    import time
    import uuid
    fake_torch = SimpleNamespace(
        cuda=SimpleNamespace(empty_cache=lambda: None, reset_peak_memory_stats=lambda: None,
                             max_memory_allocated=lambda: 1024 ** 2),
        inference_mode=nullcontext,
    )
    namespace = {
        "ChatCompletionRequest": SimpleNamespace, "Optional": __import__("typing").Optional,
        "Header": lambda default: default, "GROUP_API_KEY": "test", "MODEL_ID": "test",
        "DEFAULT_MIN_PIXELS": 200704, "DEFAULT_MAX_PIXELS": 401408,
        "convert_openai_to_qwen_messages": lambda messages, mn, mx: received.update(min_px=mn, max_px=mx) or messages,
        "gpu_lock": threading.Lock(), "torch": fake_torch, "time": time, "uuid": uuid,
        "processor": Processor(), "process_vision_info": vision,
        "model": SimpleNamespace(device="cpu", generate=lambda **kwargs: [[1, 2, 3, 4, 5]]),
    }
    exec(compile(ast.Module(body=[route], type_ignores=[]), "notebook-route", "exec"), namespace)
    req = SimpleNamespace(min_pixels=None, max_pixels=802816, messages=[], temperature=0.0, max_tokens=5)
    result = namespace["chat_completions"](req, "Bearer test")
    assert received["max_px"] == 802816
    assert received["vision"]["image_patch_size"] == 16
    assert received["processor"]["do_resize"] is False
    assert result["lab25_metrics"]["visual_tokens"] == 6
    assert result["lab25_metrics"]["processed_image_wh"] == [96, 64]
