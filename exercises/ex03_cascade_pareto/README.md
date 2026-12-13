# Bài 3 · Routing & cascade theo Pareto

**Liên hệ slides:** Phần 3 ("Thử model nhỏ trước, escalate khi cần"; ví dụ Haiku 5.5 → Sonnet 5.5).
**Liên hệ code mẫu:** `model_cascade_pareto.py` ở thư mục gốc. Bài này mở rộng thêm chi phí escalation sang người, đường Pareto và hàm chọn ngưỡng.

## Việc cần làm

Mở `cascade.py` và điền 5 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `evaluate_cascade` | Ticket escalate trả **cả hai** lần call; ticket không giải quyết được cộng `human_cost_usd` |
| 2 | `large_only` | Baseline gọi thẳng Sonnet |
| 3 | `sweep` | Chạy nhiều ngưỡng |
| 4 | `pareto_frontier` | Bỏ các điểm bị dominate theo (cost per resolved, resolution rate) |
| 5 | `choose_threshold` | Ngưỡng rẻ nhất vẫn qua eval gate |

## Chạy và tự kiểm tra

```bash
cd exercises
python ex03_cascade_pareto/cascade.py   # in bảng quét ngưỡng và ghi pareto.csv
pytest ex03_cascade_pareto -q
```

Tuỳ chọn: vẽ `pareto.csv` (trục x: `cost_per_resolved`, trục y: `resolution_rate`) bằng công cụ bạn quen.

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Ngưỡng nào được chọn với gate 90%? Nó tiết kiệm bao nhiêu % cost per resolved ticket so với gọi thẳng Sonnet?
2. Chạy lại với `human_cost_usd=1.5`. Ngưỡng tối ưu thay đổi thế nào, và vì sao?
3. Ở ngưỡng nào cascade đắt hơn gọi thẳng Sonnet? Giải thích bằng cơ chế "trả cả hai lần call".
4. Tập eval này là giả lập. Trước khi đưa ngưỡng vào production, bạn cần kiểm thêm điều gì?
