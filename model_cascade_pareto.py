import random
from dataclasses import dataclass

# Bảng giá USD / 1 triệu token (MTok) theo slide
PRICING = {
    "haiku-5.5": {"in": 0.10, "out": 0.50},
    "sonnet-5.5": {"in": 2.00, "out": 10.00},  # Đắt gấp 20x Haiku
}

@dataclass
class Ticket:
    ticket_id: int
    in_tokens: int
    out_tokens: int
    haiku_confidence: float  # Độ tự tin của Haiku (0.0 -> 1.0)
    haiku_correct: bool      # Haiku có giải quyết đúng không?
    sonnet_correct: bool     # Sonnet có giải quyết đúng không?

def calc_cost(model: str, in_tok: int, out_tok: int) -> float:
    rates = PRICING[model]
    return (in_tok / 1e6) * rates["in"] + (out_tok / 1e6) * rates["out"]

def generate_eval_dataset(n: int = 1000, seed: int = 42) -> list[Ticket]:
    """Giả lập tập eval gồm 1,000 ticket (70% dễ, 30% khó)."""
    rng = random.Random(seed)
    tickets = []
    for i in range(n):
        is_easy = rng.random() < 0.70
        in_tok = rng.randint(1500, 3000)
        out_tok = rng.randint(200, 500)

        if is_easy:
            # Ticket dễ: Haiku rất tự tin và trả lời đúng gần như tuyệt đối
            conf = round(rng.uniform(0.75, 0.99), 2)
            haiku_ok = rng.random() < 0.96
            sonnet_ok = rng.random() < 0.99
        else:
            # Ticket khó: Haiku kém tự tin và dễ trả lời sai
            conf = round(rng.uniform(0.30, 0.80), 2)
            haiku_ok = rng.random() < 0.45
            sonnet_ok = rng.random() < 0.95

        tickets.append(Ticket(i, in_tok, out_tok, conf, haiku_ok, sonnet_ok))
    return tickets

def evaluate_cascade(tickets: list[Ticket], threshold: float):
    """Chạy cascade với một mức ngưỡng (threshold) cụ thể."""
    total_cost = 0.0
    resolved = 0
    escalated = 0

    for t in tickets:
        # Bước 1: Luôn thử bằng Haiku 5.5 trước
        total_cost += calc_cost("haiku-5.5", t.in_tokens, t.out_tokens)

        if t.haiku_confidence >= threshold:
            # Độ tự tin đạt ngưỡng -> Trả lời luôn (chỉ tốn giá Haiku)
            if t.haiku_correct:
                resolved += 1
        else:
            # Độ tự tin thấp -> Escalate lên Sonnet 5.5 (tốn thêm giá Sonnet)
            escalated += 1
            total_cost += calc_cost("sonnet-5.5", t.in_tokens, t.out_tokens)
            if t.sonnet_correct:
                resolved += 1

    resolution_rate = resolved / len(tickets)
    escalation_rate = escalated / len(tickets)
    cost_per_resolved = total_cost / resolved if resolved > 0 else float("inf")

    return {
        "threshold": threshold,
        "resolution_rate": resolution_rate,
        "escalation_rate": escalation_rate,
        "total_cost": total_cost,
        "cost_per_resolved": cost_per_resolved,
    }

# --- CHẠY THỬ NGHIỆM QUÉT NGƯỠNG (PARETO COST-QUALITY) ---
if __name__ == "__main__":
    SLO_MIN_RESOLUTION = 0.90  # Eval gate: tỷ lệ giải quyết phải >= 90%
    dataset = generate_eval_dataset(n=1000)

    # Mốc so sánh: dùng 100% Sonnet 5.5 (không cascade)
    sonnet_only_cost = sum(calc_cost("sonnet-5.5", t.in_tokens, t.out_tokens) for t in dataset)
    sonnet_only_res = sum(1 for t in dataset if t.sonnet_correct)
    print(f"Baseline (100% Sonnet): Resolution={sonnet_only_res/len(dataset):.1%} | "
          f"Total=${sonnet_only_cost:.4f} | $/resolved=${sonnet_only_cost/sonnet_only_res:.5f}\n")

    print(f"{'Threshold':>9} | {'Escalate':>8} | {'Resolution':>10} | {'Total Cost':>10} | {'$/Resolved':>10} | {'SLO Gate'}")
    print("-" * 74)

    valid_configs = []
    for step in range(0, 11):
        th = round(step * 0.1, 1)
        res = evaluate_cascade(dataset, th)
        passed = res["resolution_rate"] >= SLO_MIN_RESOLUTION
        status = "PASS" if passed else "FAIL"

        if passed:
            valid_configs.append(res)

        print(f"{th:>9.1f} | {res['escalation_rate']:>7.1%} | {res['resolution_rate']:>9.1%} | "
              f"${res['total_cost']:>9.4f} | ${res['cost_per_resolved']:>9.5f} | {status}")

    # Chọn ngưỡng rẻ nhất trên đường Pareto mà vẫn qua SLOs
    best = min(valid_configs, key=lambda x: x["cost_per_resolved"])
    savings = (1 - best["total_cost"] / sonnet_only_cost) * 100
    print(f"\n==> NGƯỠNG TỐI ƯU: threshold = {best['threshold']} "
          f"(Resolution {best['resolution_rate']:.1%}, tiết kiệm {savings:.1f}% so với 100% Sonnet)")