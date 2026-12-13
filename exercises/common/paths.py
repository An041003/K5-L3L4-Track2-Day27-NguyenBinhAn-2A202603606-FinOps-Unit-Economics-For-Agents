"""Đường dẫn tới dữ liệu mẫu của từng bài, dùng chung cho code khung và lời giải."""

from pathlib import Path

EXERCISES_ROOT = Path(__file__).resolve().parent.parent


def data_path(exercise: str, filename: str) -> Path:
    """Ví dụ: data_path("ex02_attribution", "spend_logs.json")."""
    return EXERCISES_ROOT / exercise / "data" / filename
