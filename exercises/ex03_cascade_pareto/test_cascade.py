import pytest

from _loader import load_impl

m = load_impl("ex03_cascade_pareto", "cascade")
T = m.Ticket

# Mỗi call: Haiku $0.00015, Sonnet $0.003 (1,000 in + 100 out)
TOY = [
    T(1, 1_000, 100, 0.9, True, True),
    T(2, 1_000, 100, 0.5, False, True),
    T(3, 1_000, 100, 0.6, True, True),
    T(4, 1_000, 100, 0.3, False, False),
]


def test_cascade_middle_threshold():
    r = m.evaluate_cascade(TOY, 0.55)
    assert r["threshold"] == 0.55
    assert r["resolution_rate"] == pytest.approx(0.75)
    assert r["escalation_rate"] == pytest.approx(0.5)
    assert r["total_cost"] == pytest.approx(0.0066)
    assert r["cost_per_resolved"] == pytest.approx(0.0022)


def test_escalated_tickets_pay_both_calls():
    r = m.evaluate_cascade(TOY, 1.0)  # không ticket nào đạt ngưỡng -> escalate hết
    assert r["escalation_rate"] == pytest.approx(1.0)
    assert r["total_cost"] == pytest.approx(4 * 0.00015 + 4 * 0.003)
    assert r["total_cost"] > m.large_only(TOY)["total_cost"]


def test_human_cost_for_unresolved():
    r = m.evaluate_cascade(TOY, 0.55, human_cost_usd=1.0)
    assert r["total_cost"] == pytest.approx(1.0066)
    assert r["cost_per_resolved"] == pytest.approx(1.0066 / 3)


def test_large_only_baseline():
    b = m.large_only(TOY, human_cost_usd=1.0)
    assert b["threshold"] is None
    assert b["escalation_rate"] == 1.0
    assert b["resolution_rate"] == pytest.approx(0.75)
    assert b["total_cost"] == pytest.approx(0.012 + 1.0)


def test_sweep_keeps_order():
    res = m.sweep(TOY, [0.0, 0.55, 1.0])
    assert [r["threshold"] for r in res] == [0.0, 0.55, 1.0]


def test_pareto_frontier_drops_dominated_points():
    res = m.sweep(TOY, [0.0, 0.55, 1.0])
    frontier = m.pareto_frontier(res)
    assert [r["threshold"] for r in frontier] == [0.0, 0.55]


def test_choose_threshold_respects_gate():
    res = m.sweep(TOY, [0.0, 0.55, 1.0])
    assert m.choose_threshold(res, 0.7)["threshold"] == 0.55
    assert m.choose_threshold(res, 0.4)["threshold"] == 0.0
    assert m.choose_threshold(res, 0.8) is None


def test_chosen_threshold_beats_sonnet_only_on_eval_set():
    data = m.generate_eval_dataset()
    res = m.sweep(data, [round(0.1 * i, 1) for i in range(11)])
    best = m.choose_threshold(res, 0.90)
    assert best is not None and best["resolution_rate"] >= 0.90
    assert best["cost_per_resolved"] < m.large_only(data)["cost_per_resolved"]
    assert best in m.pareto_frontier(res)
