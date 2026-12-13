import pytest

from _loader import load_impl

m = load_impl("ex01_unit_economics", "cost_calculator")
Usage, Ticket = m.Usage, m.Ticket
SONNET, HAIKU, OPUS = "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5"


def test_rag_request_matches_slide():
    # Slide "Tính thử cost của một request RAG": 8,200 in + 500 out trên Sonnet 5.5
    assert m.request_cost(SONNET, Usage(uncached_input=8_200, output=500)) == pytest.approx(0.0214)


def test_cache_read_and_write_multipliers():
    assert m.request_cost(SONNET, Usage(cache_read=8_000)) == pytest.approx(0.0008)
    assert m.request_cost(SONNET, Usage(cache_write=8_000)) == pytest.approx(0.02)
    assert m.request_cost(SONNET, Usage(cache_write=8_000), ttl="1h") == pytest.approx(0.032)
    assert m.request_cost(HAIKU, Usage(cache_read=10_000)) == pytest.approx(0.0001)


def test_reasoning_tokens_billed_as_output():
    out = m.request_cost(OPUS, Usage(output=1_000))
    think = m.request_cost(OPUS, Usage(reasoning=1_000))
    assert out == pytest.approx(0.02)
    assert think == pytest.approx(out)


def test_long_context_haiku():
    assert m.rates_for(HAIKU, 100_000) == (0.10, 0.50)
    assert m.rates_for(HAIKU, 100_001) == (0.50, 2.50)
    assert m.request_cost(HAIKU, Usage(uncached_input=50_000, output=1_000)) == pytest.approx(0.0055)
    assert m.request_cost(HAIKU, Usage(uncached_input=150_000, output=1_000)) == pytest.approx(0.0775)


def test_long_context_counts_cached_tokens():
    # 20k uncached + 90k cache read = 110k prompt tokens -> long-context
    usage = Usage(uncached_input=20_000, cache_read=90_000)
    assert m.request_cost(HAIKU, usage) == pytest.approx(0.0145)


def test_batch_halves_cost():
    usage = Usage(uncached_input=10_000, output=2_000)
    assert m.request_cost(SONNET, usage) == pytest.approx(0.04)
    assert m.request_cost(SONNET, usage, batch=True) == pytest.approx(0.02)


def test_unknown_model_raises():
    with pytest.raises(ValueError):
        m.request_cost("gpt-unknown", Usage(uncached_input=1))


def test_ticket_cost_includes_tools_and_human():
    call = (SONNET, Usage(uncached_input=3_000, output=400))
    t = Ticket("t1", calls=[call] * 3, tool_cost_usd=0.002, human_escalation_cost_usd=1.5)
    assert m.ticket_cost(t) == pytest.approx(1.532)


def test_cost_per_resolved_divides_by_resolved_only():
    call = (SONNET, Usage(uncached_input=3_000, output=400))
    ok = Ticket("ok", calls=[call] * 3, tool_cost_usd=0.002, resolved_by_agent=True)
    fail = Ticket("fail", calls=[call] * 3, tool_cost_usd=0.002, human_escalation_cost_usd=1.5)
    assert m.cost_per_resolved_ticket([ok, fail]) == pytest.approx(1.564)


def test_no_resolved_ticket_is_infinite():
    t = Ticket("x", calls=[(HAIKU, Usage(uncached_input=100))])
    assert m.cost_per_resolved_ticket([t]) == float("inf")


def test_cheaper_calls_can_cost_more_per_resolved_ticket():
    call = Usage(uncached_input=3_000, output=400)
    assert m.request_cost(HAIKU, call) < m.request_cost(SONNET, call)
    a = m.cost_per_resolved_ticket(m.build_scenario(SONNET, calls_per_ticket=3, resolved_count=92))
    b = m.cost_per_resolved_ticket(m.build_scenario(HAIKU, calls_per_ticket=4, resolved_count=70))
    assert a == pytest.approx(15.2 / 92)
    assert b == pytest.approx(45.4 / 70)
    assert b > a
