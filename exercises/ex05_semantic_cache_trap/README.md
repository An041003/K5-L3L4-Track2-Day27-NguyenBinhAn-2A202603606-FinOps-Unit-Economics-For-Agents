# Bài 5 · Semantic-cache trap

**Liên hệ slides:** Phần 3 (semantic cache, "Similarity score cao nghĩa là câu trả lời cũ vẫn đúng" ở slide hiểu lầm thường gặp).
**Liên hệ code mẫu:** `semantic_cache.py` ở thư mục gốc (ngưỡng 0.85, embedding Gemini).

## Bối cảnh

`data/near_miss.jsonl` có 16 cặp câu hỏi đã gắn nhãn:

- 8 cặp **near-miss**: chỉ khác mã đơn, số điện thoại hoặc mã giảm giá, nên đáp án **khác nhau**.
- 8 cặp **paraphrase**: diễn đạt khác nhưng **cùng** đáp án.

Bài dùng embedding offline (character trigram) để chạy không cần API key.

## Việc cần làm

Mở `trap.py` và điền 5 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `score_pairs` | Tính cosine similarity cho từng cặp |
| 2 | `evaluate_threshold` | Đếm hits, true hits, false hits; tính false-hit rate |
| 3 | `sweep` | Chạy nhiều ngưỡng |
| 4 | `extract_entities` | Lấy các từ có chữ số (mã đơn, số điện thoại, mã giảm giá) |
| 5 | `entity_guard` | Chỉ cho dùng cache khi hai câu có cùng entity |

## Chạy và tự kiểm tra

```bash
cd exercises
python ex05_semantic_cache_trap/trap.py
pytest ex05_semantic_cache_trap -q
```

## Thử với embedding thật (tuỳ chọn)

Chép hàm `get_embedding` từ `semantic_cache.py` (cần biến môi trường `GEMINI_API_KEY`), rồi gọi
`score_pairs(load_pairs(), embed_fn=get_embedding)`. Lưu ý: đừng `import semantic_cache`, vì file đó chạy demo ngay khi được import.

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Ở ngưỡng 0.85 (ngưỡng trong `semantic_cache.py`), false-hit rate là bao nhiêu? Một false hit gây hậu quả gì cho khách hàng?
2. Vì sao tăng ngưỡng lên 0.95 không phải là lời giải tốt?
3. Entity guard xử lý được near-miss, nhưng sẽ bỏ sót loại khác biệt nào (ví dụ: "có" vs "không", ngày tháng viết bằng chữ)?
4. Với embedding thật, paraphrase có điểm cao hơn. Điều đó làm bẫy near-miss nhẹ đi hay nặng thêm? Hãy đo nếu bạn có API key.
