# Ngày 27 · FinOps: Unit economics cho AI agent

AI20K in Action - VinUniversity

Repo này gồm hai phần:

- **Code mẫu** ở thư mục gốc: ba script minh hoạ các kỹ thuật trong bài giảng.
- **Bài tập** trong `exercises/`: bảy bài có chỗ `TODO` cần điền, kèm test tự chấm.

## Cấu trúc

```
.
├── finops_trace_tagging.py    # Gắn tag cho mỗi LLM call, phân bổ cost theo user / tenant / plan
├── model_cascade_pareto.py    # Cascade Haiku → Sonnet, quét ngưỡng confidence, chọn ngưỡng qua eval gate
├── semantic_cache.py          # Semantic cache bằng embedding Gemini (cần API key)
├── requirements.txt           # Thư viện cho code mẫu
└── exercises/                 # 7 bài tập, xem exercises/README.md
```

## Cài đặt

Cần Python 3.10 trở lên.

```bash
python3 -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
pip install -r requirements.txt               # cho code mẫu
pip install -r exercises/requirements.txt     # cho bài tập
```

## Chạy code mẫu

| Script | Minh hoạ | Cần API key |
|---|---|---|
| `finops_trace_tagging.py` | Gateway từ chối call thiếu tag bắt buộc (`user_id`, `feature`, `model`); báo cáo cost theo user, feature, plan | Không |
| `model_cascade_pareto.py` | Quét ngưỡng cascade trên 1.000 ticket giả lập, so cost với resolution rate, chọn ngưỡng rẻ nhất vẫn qua eval gate | Không |
| `semantic_cache.py` | Câu hỏi diễn đạt khác nhưng cùng ý được trả từ cache, không gọi LLM | Có (Gemini) |

```bash
python finops_trace_tagging.py
python model_cascade_pareto.py
```

`semantic_cache.py` gọi Gemini API, nên cần đặt API key trước khi chạy:

```bash
export GEMINI_API_KEY="..."   # hướng dẫn tạo key: https://aistudio.google.com/docs/api-key
python semantic_cache.py
```

Không commit API key vào repo. File `.env` đã nằm trong `.gitignore`.

## Bài tập

Cả 7 bài đều chạy offline, không cần API key. Hướng dẫn chi tiết, danh sách bài và cách nộp nằm ở
[exercises/README.md](exercises/README.md).

```bash
cd exercises
pytest -q          # chạy test của tất cả các bài
```

| Bài | Chủ đề | Dựa trên code mẫu |
|---|---|---|
| 1 | Unit economics, cost per resolved ticket | |
| 2 | Visibility & attribution, showback report | `finops_trace_tagging.py` |
| 3 | Routing & cascade theo Pareto | `model_cascade_pareto.py` |
| 4 | Prompt caching | |
| 5 | Semantic-cache trap (false hit) | `semantic_cache.py` |
| 6 | Log sampling cho agent | |
| 7 | Cut-validation gate | |
