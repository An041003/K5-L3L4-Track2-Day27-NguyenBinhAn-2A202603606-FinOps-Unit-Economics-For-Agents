# Bài 6 · Log sampling cho AI agent

**Liên hệ slides:** Phần 2 ("Khi volume log quá cao", "Sampling điển hình cho AI agent").

## Bối cảnh

Mỗi request của agent sinh khoảng 10 log (mỗi bước loop, mỗi tool call). `generate_traces()` tạo 5,000 trace giả lập,
có trace lỗi, trace chậm hơn 10s và trace có cost trên $1.

## Việc cần làm

Mở `sampler.py` và điền 5 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `must_keep_trace` | Tail sampling: giữ trace có ERROR/WARN, chậm hơn 10s, hoặc cost > $1 |
| 2 | `keep_log` | Trace bình thường: 10% INFO, 1% DEBUG theo `bucket(trace_id)` |
| 3 | `apply_policy` | Danh sách log được giữ |
| 4 | `log_cost` | Cost ingest theo GB + index theo event (giá niêm yết Datadog trong slide) |
| 5 | `summarize` | Tổng log, log giữ lại, mức giảm, số ERROR giữ được |

## Chạy và tự kiểm tra

```bash
cd exercises
python ex06_log_sampling/sampler.py
pytest ex06_log_sampling -q
```

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Mức giảm volume bạn đo được là bao nhiêu lần? Vì sao thấp hơn mức "10–100×" ghi trên slide?
2. Vì sao dùng chung một `bucket(trace_id)` cho mọi log của một trace thay vì tung đồng xu riêng cho từng log?
3. Hai luật "chậm hơn 10s" và "cost > $1" cần tail sampling. Head sampling sẽ bỏ sót gì?
4. Nếu đội debug cần xem pattern của request bình thường, bạn chỉnh policy thế nào mà không vỡ ngân sách log?
