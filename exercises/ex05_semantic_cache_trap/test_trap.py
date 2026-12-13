import pytest

from _loader import load_impl

m = load_impl("ex05_semantic_cache_trap", "trap")

HAND = [
    {"cached": "a #1", "incoming": "a #2", "same_answer": False, "similarity": 0.97},
    {"cached": "b", "incoming": "b?", "same_answer": True, "similarity": 0.92},
    {"cached": "c", "incoming": "cc", "same_answer": True, "similarity": 0.80},
    {"cached": "d #3", "incoming": "d #4", "same_answer": False, "similarity": 0.95},
]


def test_score_pairs_adds_similarity():
    pairs = [{"cached": "Phí ship là bao nhiêu?", "incoming": "Phí ship là bao nhiêu?", "same_answer": True}]
    scored = m.score_pairs(pairs)
    assert scored[0]["similarity"] == pytest.approx(1.0)
    assert scored[0]["same_answer"] is True and scored[0]["cached"] == pairs[0]["cached"]


def test_score_pairs_uses_embed_fn():
    calls = []

    def fake(text):
        calls.append(text)
        return m.embed("x")

    m.score_pairs([{"cached": "a", "incoming": "b", "same_answer": True}], embed_fn=fake)
    assert calls == ["a", "b"]


def test_evaluate_threshold_counts():
    r = m.evaluate_threshold(HAND, 0.90)
    assert (r["hits"], r["true_hits"], r["false_hits"]) == (3, 1, 2)
    assert r["hit_rate"] == pytest.approx(0.75)
    assert r["false_hit_rate"] == pytest.approx(2 / 3)
    assert r["threshold"] == 0.90


def test_no_hits_gives_zero_false_hit_rate():
    r = m.evaluate_threshold(HAND, 0.99)
    assert r["hits"] == 0 and r["false_hit_rate"] == 0.0


def test_guard_blocks_hits():
    r = m.evaluate_threshold(HAND, 0.90, guard=lambda a, b: "#" not in a)
    assert (r["hits"], r["false_hits"]) == (1, 0)


def test_sweep_order():
    assert [r["threshold"] for r in m.sweep(HAND, [0.8, 0.9, 0.99])] == [0.8, 0.9, 0.99]


def test_extract_entities():
    assert m.extract_entities("Đơn #48213 giao chưa?") == {"48213"}
    assert m.extract_entities("Mã giảm giá sale50 còn không?") == {"SALE50"}
    assert m.extract_entities("Số 0903123456, đơn #77") == {"0903123456", "77"}
    assert m.extract_entities("Phí ship nội thành?") == frozenset()


def test_entity_guard():
    assert m.entity_guard("Đơn #48213 ở đâu?", "Đơn hàng #48213 đang ở đâu vậy?")
    assert not m.entity_guard("Đơn #48213 ở đâu?", "Đơn #48291 ở đâu?")
    assert m.entity_guard("Có trả góp không?", "Shop có trả góp không?")


def test_trap_on_near_miss_set_and_guard_fixes_it():
    scored = m.score_pairs(m.load_pairs())
    plain = m.evaluate_threshold(scored, 0.85)
    guarded = m.evaluate_threshold(scored, 0.85, guard=m.entity_guard)
    assert plain["false_hits"] >= 5
    assert plain["false_hit_rate"] > 0.5
    assert guarded["false_hits"] == 0
