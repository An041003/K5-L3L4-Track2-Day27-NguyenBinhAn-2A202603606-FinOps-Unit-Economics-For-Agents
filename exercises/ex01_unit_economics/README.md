# Bài 1 · Unit economics

**Liên hệ slides:** Phần 1 (cost per token, bảng giá, tính thử một request RAG, cost per resolved ticket).

## Mục tiêu

- Tính cost của một request từ năm loại token: uncached input, cache write, cache read, output, reasoning.
- Áp đúng giá long-context và Batch.
- Tính **cost per resolved ticket** và thấy vì sao model rẻ hơn per call có thể đắt hơn per ticket.

## Việc cần làm

Mở `cost_calculator.py` và điền 4 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `rates_for` | Lấy giá input/output; prompt **vượt** ngưỡng long-context thì đổi giá |
| 2 | `request_cost` | Cộng 5 loại token, mỗi loại một rate; `batch=True` thì giảm 50% |
| 3 | `ticket_cost` | Cộng mọi model call, tool cost và human escalation cost |
| 4 | `cost_per_resolved_ticket` | Tổng cost chia số ticket **agent giải quyết được** |

Bảng giá nằm ở `common/pricing.py`. Reasoning tokens tính theo giá output.

## Chạy và tự kiểm tra

```bash
cd exercises
python ex01_unit_economics/cost_calculator.py
pytest ex01_unit_economics -q
```

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Chạy file: cấu hình B (Haiku) rẻ hơn A (Sonnet) bao nhiêu lần **per call**, và đắt hơn bao nhiêu lần **per resolved ticket**? Term nào chiếm phần lớn cost của B?
2. Chi phí escalation $1.50/ticket là giả định. Với giá trị nào thì A và B có cost per resolved ticket bằng nhau?
3. Vì sao đo theo "requests served" hay "per token" có thể đánh lừa đội vận hành?
