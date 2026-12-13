# Bài 7 · Cut-validation gate

**Liên hệ slides:** Phần 4 ("Forecast bằng scenario, ship bằng gate"); Lab 27, mục "Showback and gate".

## Bối cảnh

Mọi lần cắt cost phải qua eval gate và SLOs trước khi ship. `data/` có một baseline (100% Sonnet 5.5),
file SLO và 4 ứng viên cắt cost:

| File | Ứng viên |
|---|---|
| `cut_cascade_th06.json` | Cascade Haiku → Sonnet, ngưỡng 0.6 (kết quả của bài 3) |
| `cut_haiku_only.json` | Chuyển hết sang Haiku 5.5 |
| `cut_scale_to_zero.json` | Self-hosted, scale-to-zero ban đêm (có cold start) |
| `cut_prefix_order_id_first.json` | Bật prompt cache nhưng đặt order ID lên đầu prompt |

## Việc cần làm

Mở `gate.py` và điền 2 chỗ TODO:

| TODO | Hàm | Yêu cầu chính |
|---|---|---|
| 1 | `percentile` | Nearest-rank percentile |
| 2 | `validate_cut` | 5 kiểm tra theo đúng thứ tự, trả về mã lỗi |

`main()` đã có sẵn: in báo cáo và trả exit code 0 (PASS) hoặc 1 (FAIL).

## Chạy và tự kiểm tra

```bash
cd exercises
for f in ex07_cut_gate/data/cut_*.json; do
  python ex07_cut_gate/gate.py ex07_cut_gate/data/baseline.json "$f"; echo "exit=$?"
done
pytest ex07_cut_gate -q
```

## Câu hỏi (trả lời trong `ANSWERS.md`)

1. Ứng viên nào rẻ nhất? Vì sao nó vẫn bị loại?
2. Scale-to-zero giữ nguyên eval score nhưng vẫn FAIL. Đề xuất một cách giữ phần lớn khoản tiết kiệm mà vẫn qua SLO time-to-first-token.
3. Vì sao gate cũng phải fail khi cost **không giảm** (ứng viên order ID lên đầu)?
4. Bạn sẽ gắn script này vào đâu trong quy trình (CI, trước khi đổi cấu hình router, ...) và ai được quyền override?
