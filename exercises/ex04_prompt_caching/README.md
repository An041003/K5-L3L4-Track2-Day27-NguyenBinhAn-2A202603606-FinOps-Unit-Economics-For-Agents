# Bài 4 · Prompt caching

**Liên hệ slides:** Phần 3 ("Prefix cache: phần ổn định đứng trước", "Prompt caching đáng bao nhiêu?", bảng hệ số cache).

## Việc cần làm

Mở `caching.py` và điền 5 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `expected_request_cost` | Hit đọc cache giá rẻ, miss **ghi** cache với write premium |
| 2 | `monthly_cost` | Nhân lên quy mô |
| 3 | `break_even_hit_rate` | Hit rate tối thiểu để cache có lời |
| 4 | `shared_prefix_tokens` | Tokens chung tính từ đầu prompt |
| 5 | `simulate_hits` | So sánh hai layout: prefix ổn định trước và order ID lên đầu |

Kết quả đúng phải khớp slide: không cache $0.0214/request (≈ $64k/tháng ở 100k request/ngày), cache hit 80% còn $0.01004/request (≈ $30k/tháng).

## Chạy và tự kiểm tra

```bash
cd exercises
python ex04_prompt_caching/caching.py
pytest ex04_prompt_caching -q
```

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Hit rate hoà vốn với TTL 5 phút và TTL 1 giờ là bao nhiêu? Khi nào nên trả thêm cho TTL 1 giờ?
2. Vì sao layout "order ID lên đầu" làm hit rate gần như về 0 mà vẫn phải trả write premium?
3. Sau khi cache, output chiếm khoảng bao nhiêu phần cost của request? Đòn bẩy tiếp theo là gì?
4. (Lab, tuỳ chọn) Lặp lại thí nghiệm thứ tự prefix trên llama.cpp: so hit rate và time-to-first-token giữa hai layout.
