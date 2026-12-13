# Bài tập Ngày 27 · FinOps: Unit economics cho agent

AI20K in Action - VinUniversity

Bộ bài tập đi theo 4 phần của bài giảng và các bài của Lab 27. Mỗi bài là một file Python có các chỗ `TODO`
cần điền, kèm test tự chấm. Tất cả chạy offline, không cần API key. Giá model lấy từ `common/pricing.py`, khớp bảng giá trong slides.

## Cài đặt

Cần Python 3.10 trở lên.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r exercises/requirements.txt
```

## Cách làm

1. Đọc `README.md` trong thư mục của từng bài.
2. Điền các chỗ `TODO` trong file `.py` của bài đó (không sửa file `test_*.py`).
3. Chạy file để xem kết quả, rồi chạy test để tự kiểm tra:

```bash
cd exercises
python ex01_unit_economics/cost_calculator.py
pytest ex01_unit_economics -q      # một bài
pytest -q                          # tất cả các bài
```

4. Trả lời câu hỏi của từng bài trong `ANSWERS.md`.

## Danh sách bài

| Bài | Thư mục | Phần trong slides | Bạn sẽ làm |
|---|---|---|---|
| 1 | `ex01_unit_economics` | Phần 1 · Unit economics | Tính cost per request (5 loại token, long-context, Batch) và cost per resolved ticket |
| 2 | `ex02_attribution` | Phần 2 · Visibility & attribution | Kiểm 3 tag bắt buộc, map log gateway sang bảng dạng FOCUS, sinh showback report Markdown |
| 3 | `ex03_cascade_pareto` | Phần 3 · Routing & cascade | Quét ngưỡng Haiku → Sonnet, vẽ đường Pareto, chọn ngưỡng qua eval gate |
| 4 | `ex04_prompt_caching` | Phần 3 · Caching | Cost kỳ vọng khi có cache, hit rate hoà vốn, thứ tự prefix |
| 5 | `ex05_semantic_cache_trap` | Phần 3 · Semantic cache | Đo false-hit rate trên tập near-miss, thêm entity guard |
| 6 | `ex06_log_sampling` | Phần 2 · Log sampling | Áp policy sampling cho trace của agent, đo mức giảm volume và cost log |
| 7 | `ex07_cut_gate` | Phần 4 · Forecast & gate | Script pass/fail cho mỗi lần cắt cost (eval score, p95 latency, p95 TTFT, cost) |

Liên hệ với code mẫu ở thư mục gốc: bài 2 mở rộng `finops_trace_tagging.py`, bài 3 mở rộng `model_cascade_pareto.py`,
bài 5 dựa trên `semantic_cache.py`.

## Nộp bài

Nộp cả thư mục `exercises/` gồm:

- Code đã điền đủ `TODO`, chạy `pytest -q` không lỗi.
- `ANSWERS.md` với câu trả lời cho từng bài.
- Kết quả chạy để đối chiếu với deliverable của Lab 27:
  - **Cost ledger per resolved ticket**: output của bài 1.
  - **Router Pareto**: file `pareto.csv` sinh ra từ bài 3 (kèm biểu đồ nếu có).
  - **Showback report Markdown**: lưu output bài 2 thành `showback.md` (`python ex02_attribution/attribution.py > showback.md`).
  - **Script pass/fail cho mỗi lần cắt**: kết quả chạy bài 7 với cả 4 ứng viên.

## Chấm điểm

- Phần tự động: số test pass của từng bài.
- Phần câu hỏi: lập luận dựa trên số liệu bạn chạy được, đặc biệt là cost per resolved ticket và việc mỗi lần cắt có qua gate hay không.
- Ngưỡng điểm: TA công bố trước buổi lab.
