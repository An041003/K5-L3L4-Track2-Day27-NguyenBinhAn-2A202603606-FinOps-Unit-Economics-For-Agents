"""Nạp module bài làm để test.

Mặc định test chấm code trong thư mục bài tập của sinh viên.
Giảng viên có thể chấm lời giải mẫu bằng biến môi trường SOLUTIONS_DIR:

    SOLUTIONS_DIR=../instructor_solutions pytest
"""

import importlib.util
import os
import sys
from pathlib import Path

EXERCISES_ROOT = Path(__file__).resolve().parent
if str(EXERCISES_ROOT) not in sys.path:
    sys.path.insert(0, str(EXERCISES_ROOT))


def load_impl(exercise: str, module: str):
    solutions = os.environ.get("SOLUTIONS_DIR")
    base = Path(solutions).resolve() / exercise if solutions else EXERCISES_ROOT / exercise
    path = base / f"{module}.py"
    name = f"impl_{exercise}_{module}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
