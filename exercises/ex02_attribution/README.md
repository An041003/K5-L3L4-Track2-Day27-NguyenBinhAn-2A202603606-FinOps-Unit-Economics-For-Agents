# Bài 2 · Visibility & attribution

**Liên hệ slides:** Phần 2 (cost attribution, "CFO hỏi: $50k tháng này, ai tốn?", tag gắn vào trace).
**Liên hệ code mẫu:** `finops_trace_tagging.py` ở thư mục gốc.

## Bối cảnh

Invoice của provider hiếm khi có tenant hay feature, nên tag phải gắn ở gateway.
`data/spend_logs.json` là 12 dòng log gateway dạng `LiteLLM_SpendLogs` (rút gọn): có dòng thiếu tag,
có dòng chạy ở dev/staging, có dòng không có tenant.

## Việc cần làm

Mở `attribution.py` và điền 5 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `parse_tags` | Tách `"key:value"`, bỏ tag hỏng |
| 2 | `missing_required_tags` | Kiểm 3 tag tối thiểu: `user_id`, `feature`, `model` |
| 3 | `to_focus_row` | Map log sang bảng dạng FOCUS (rút gọn) |
| 4 | `showback_markdown` | Bảng Markdown theo tenant/feature, chỉ prod, có nhóm `(untagged)` |
| 5 | `untagged_share` | Tỉ lệ spend prod thiếu tag bắt buộc |

## Chạy và tự kiểm tra

```bash
cd exercises
python ex02_attribution/attribution.py
pytest ex02_attribution -q
```

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Nếu CFO hỏi "tenant nào tốn nhất tháng này?", report của bạn trả lời gì? Phần `(untagged)` ảnh hưởng thế nào tới câu trả lời?
2. Đề xuất một luật ở gateway để `untagged_share` về 0 mà không chặn nhầm request hợp lệ.
3. Bạn sẽ bắt đầu bằng showback hay chargeback cho các tenant này? Nêu một rủi ro của lựa chọn đó.
