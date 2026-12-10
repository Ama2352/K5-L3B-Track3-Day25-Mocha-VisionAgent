import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture(scope="session")
def demo_submission(tmp_path_factory):
    """Bộ ảnh synthetic + chạy toàn bộ pipeline bằng mock-vlm (không cần endpoint Colab/GPU)."""
    import make_synthetic_dataset
    import run_lab

    d = tmp_path_factory.mktemp("demo") / "submission"
    make_synthetic_dataset.build(d, seed=25)
    shutil.copy(ROOT / "submission" / "converter.py", d / "converter.py")
    assert run_lab.main(["all", "--submission", str(d), "--backend", "mock"]) == 0
    return d
