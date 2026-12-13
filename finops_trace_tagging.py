from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional

# Bảng giá theo USD / 1 triệu token (MTok)
PRICE_TABLE = {
    "claude-sonnet-5-5": {"input": 2.0, "output": 10.0},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
}

@dataclass
class TraceLog:
    user_id: str
    feature: str
    model: str
    tenant_id: str
    env: str
    plan: str
    input_tokens: int
    output_tokens: int
    cost_usd: float

class LLMGateway:
    def __init__(self):
        self.traces: list[TraceLog] = []

    def call_llm(
        self,
        *,
        user_id: Optional[str],
        feature: Optional[str],
        model: Optional[str],
        input_tokens: int,
        output_tokens: int,
        tenant_id: str = "unknown",
        env: str = "prod",
        plan: str = "free",
    ) -> TraceLog:
        # Quy tắc bắt buộc: Mọi LLM call cần tối thiểu 3 tag
        if not all([user_id, feature, model]):
            raise ValueError("Thiếu tag bắt buộc! Mọi LLM call phải có: user_id, feature, model.")

        if model not in PRICE_TABLE:
            raise ValueError(f"Model '{model}' chưa có trong bảng giá.")

        # Tính chi phí của request
        rates = PRICE_TABLE[model]
        cost = (input_tokens / 1e6) * rates["input"] + (output_tokens / 1e6) * rates["output"]

        trace = TraceLog(
            user_id=user_id,
            feature=feature,
            model=model,
            tenant_id=tenant_id,
            env=env,
            plan=plan,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost,
        )
        self.traces.append(trace)
        return trace

    def cfo_report(self, only_prod: bool = True):
        # Tách noise từ môi trường dev/staging nếu cần
        data = [t for t in self.traces if (t.env == "prod" if only_prod else True)]
        total_cost = sum(t.cost_usd for t in data)

        print(f"=== BÁO CÁO FINOPS ({'CHỈ PROD' if only_prod else 'TẤT CẢ ENV'}) ===")
        print(f"Tổng chi phí: ${total_cost:.4f}\n")

        def print_breakdown(title: str, key_fn):
            buckets = defaultdict(float)
            for t in data:
                buckets[key_fn(t)] += t.cost_usd
            print(f"--- {title} ---")
            for k, v in sorted(buckets.items(), key=lambda x: x[1], reverse=True):
                pct = (v / total_cost * 100) if total_cost > 0 else 0
                print(f"  {k:<20}: ${v:.4f} ({pct:.1f}%)")
            print()

        print_breakdown("Per Feature (Ưu tiên tối ưu)", lambda t: t.feature)
        print_breakdown("Per Model (So sánh cost/value)", lambda t: t.model)
        print_breakdown("Per Tenant (Multi-tenant billing)", lambda t: t.tenant_id)
        print_breakdown("Per User (Tìm power user)", lambda t: t.user_id)
        print_breakdown("Per Cohort / Plan (Margin analysis)", lambda t: t.plan)


# --- CHẠY THỬ NGHIỆM ---
if __name__ == "__main__":
    gateway = LLMGateway()

    # 1. Giả lập lưu lượng gọi LLM thực tế (prod) và thử nghiệm (dev)
    sample_calls = [
        # Power user thuộc gói enterprise dùng tính năng summary rất nặng
        dict(user_id="u_001", feature="summary", model="claude-sonnet-5-5",
             tenant_id="acme_corp", env="prod", plan="enterprise",
             input_tokens=150_000, output_tokens=20_000),
        # Người dùng gói free nhưng lại được gọi model đắt -> cảnh báo margin!
        dict(user_id="u_002", feature="support_chat", model="claude-sonnet-5-5",
             tenant_id="startup_x", env="prod", plan="free",
             input_tokens=50_000, output_tokens=10_000),
        # Tác vụ nhẹ đã được route sang Haiku -> rất rẻ
        dict(user_id="u_003", feature="faq_bot", model="claude-haiku-5-5",
             tenant_id="acme_corp", env="prod", plan="enterprise",
             input_tokens=80_000, output_tokens=15_000),
        # Kỹ sư chạy test trên môi trường dev -> cần tách khỏi hóa đơn prod
        dict(user_id="dev_truong", feature="summary", model="claude-sonnet-5-5",
             tenant_id="internal", env="dev", plan="internal",
             input_tokens=500_000, output_tokens=50_000),
    ]

    for call in sample_calls:
        gateway.call_llm(**call)

    # 2. Thử gọi thiếu tag bắt buộc -> Gateway chặn ngay lập tức
    try:
        gateway.call_llm(user_id=None, feature="summary", model="claude-haiku-5-5",
                         input_tokens=1000, output_tokens=200)
    except ValueError as e:
        print(f"[BLOCKED] {e}\n")

    # 3. Xuất báo cáo trả lời CFO (đã lọc bỏ noise của dev)
    gateway.cfo_report(only_prod=True)