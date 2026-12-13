"""Bảng giá dùng chung cho mọi bài tập Ngày 27.

Đơn vị: USD cho 1 triệu token (MTok). Số liệu khớp bảng giá Anthropic dùng trong slides.
Giá thay đổi theo thời gian: luôn coi bảng này là *tham số*, không phải hằng số vĩnh viễn.
"""

MTOK = 1_000_000

# Giá input / output per MTok.
PRICES = {
    "claude-opus-5-5": {"input": 4.00, "output": 20.00},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
}

# Long-context: khi tổng prompt tokens của request vượt ngưỡng,
# cả input và output tính theo giá bên dưới (per MTok).
LONG_CONTEXT = {
    "claude-haiku-5-5": {"threshold": 100_000, "input": 0.50, "output": 2.50},
}

# Prompt caching: hệ số nhân trên giá input của model.
CACHE_WRITE_MULT = {"5m": 1.25, "1h": 2.0}
CACHE_READ_MULT = {
    "claude-opus-5-5": 0.05,
    "claude-sonnet-5-5": 0.05,
    "claude-haiku-5-5": 0.10,
}

# Batch API: giảm 50% cả input lẫn output.
BATCH_DISCOUNT = 0.5

# Reasoning (thinking) tokens được tính theo giá output.
