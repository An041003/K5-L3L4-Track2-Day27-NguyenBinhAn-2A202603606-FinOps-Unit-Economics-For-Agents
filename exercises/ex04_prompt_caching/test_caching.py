import pytest

from _loader import load_impl

m = load_impl("ex04_prompt_caching", "caching")
SONNET, HAIKU = "claude-sonnet-5-5", "claude-haiku-5-5"


def test_matches_slide_numbers():
    no_cache = m.expected_request_cost(SONNET, 8_000, 200, 500)
    cached = m.expected_request_cost(SONNET, 8_000, 200, 500, hit_rate=0.8)
    assert no_cache == pytest.approx(0.0214)
    assert cached == pytest.approx(0.01004)
    assert m.monthly_cost(no_cache, 100_000) == pytest.approx(64_200)
    assert m.monthly_cost(cached, 100_000) == pytest.approx(30_120)


def test_low_hit_rate_costs_more_than_no_cache():
    assert m.expected_request_cost(SONNET, 8_000, 200, 500, hit_rate=0.1) > \
        m.expected_request_cost(SONNET, 8_000, 200, 500)


def test_ttl_1h_write_premium():
    # hit 0: toàn bộ prefix ghi cache với hệ số 2x
    assert m.expected_request_cost(SONNET, 8_000, 0, 0, hit_rate=0.0, ttl="1h") == pytest.approx(0.032)


def test_break_even_hit_rate():
    assert m.break_even_hit_rate(SONNET) == pytest.approx(0.25 / 1.20)
    assert m.break_even_hit_rate(SONNET, "1h") == pytest.approx(1 / 1.95)
    assert m.break_even_hit_rate(HAIKU) == pytest.approx(0.25 / 1.15)
    h = m.break_even_hit_rate(SONNET)
    assert m.expected_request_cost(SONNET, 8_000, 0, 0, hit_rate=h) == pytest.approx(
        m.expected_request_cost(SONNET, 8_000, 0, 0))


def test_shared_prefix_tokens():
    a, _ = m.build_prompt("A1", stable_first=True)
    b, _ = m.build_prompt("B2", stable_first=True)
    assert m.shared_prefix_tokens(a, b) == 8_000
    c, _ = m.build_prompt("A1", stable_first=False)
    d, _ = m.build_prompt("B2", stable_first=False)
    assert m.shared_prefix_tokens(c, d) == 0
    assert m.shared_prefix_tokens(a, a) == sum(seg[2] for seg in a)


def test_simulate_hits_layouts():
    orders = ["A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8"]
    assert m.simulate_hits(orders, stable_first=True) == (9, 1)
    assert m.simulate_hits(orders, stable_first=False) == (2, 8)
