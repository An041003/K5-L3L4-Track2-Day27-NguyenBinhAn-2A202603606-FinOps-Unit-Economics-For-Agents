import pytest

from _loader import load_impl

m = load_impl("ex06_log_sampling", "sampler")


def trace(tid="t", latency=1.0, cost=0.01, levels=("INFO", "DEBUG")):
    return {"trace_id": tid, "latency_s": latency, "cost_usd": cost,
            "logs": [{"level": lv, "step": i} for i, lv in enumerate(levels)]}


def find_id(lo, hi):
    return next(f"x{i}" for i in range(10_000) if lo <= m.bucket(f"x{i}") < hi)


def test_must_keep_rules():
    assert not m.must_keep_trace(trace())
    assert m.must_keep_trace(trace(levels=("INFO", "ERROR")))
    assert m.must_keep_trace(trace(levels=("WARN",)))
    assert m.must_keep_trace(trace(latency=10.01))
    assert not m.must_keep_trace(trace(latency=10.0))
    assert m.must_keep_trace(trace(cost=1.01))
    assert not m.must_keep_trace(trace(cost=1.0))


def test_keep_log_uses_trace_bucket():
    deep = trace(tid=find_id(0.0, 0.01))    # trong 1%: giữ cả INFO lẫn DEBUG
    mid = trace(tid=find_id(0.01, 0.10))    # trong 10%: chỉ giữ INFO
    out = trace(tid=find_id(0.5, 1.0))      # ngoài 10%: bỏ hết
    info, debug = {"level": "INFO"}, {"level": "DEBUG"}
    assert m.keep_log(deep, info) and m.keep_log(deep, debug)
    assert m.keep_log(mid, info) and not m.keep_log(mid, debug)
    assert not m.keep_log(out, info) and not m.keep_log(out, debug)


def test_must_keep_trace_keeps_every_log():
    t = trace(tid=find_id(0.5, 1.0), latency=25.0, levels=("INFO", "DEBUG", "DEBUG"))
    assert all(m.keep_log(t, log) for log in t["logs"])


def test_apply_policy_shape():
    t = trace(tid="slow", latency=12.0, levels=("INFO", "DEBUG"))
    assert m.apply_policy([t]) == [("slow", "INFO"), ("slow", "DEBUG")]


def test_log_cost():
    assert m.log_cost(1_000_000, 2.0) == pytest.approx(1.90)
    assert m.log_cost(0, 4.0) == 0.0


def test_summary_on_generated_traces():
    traces = m.generate_traces()
    s = m.summarize(traces)
    assert s["total_logs"] == 50_000
    assert s["error_logs_kept"] == s["error_logs_total"] > 0
    assert 4.0 < s["reduction"] < 10.0
    normal = [t for t in traces if not m.must_keep_trace(t)]
    info = [(t, lg) for t in normal for lg in t["logs"] if lg["level"] == "INFO"]
    kept_info = sum(m.keep_log(t, lg) for t, lg in info) / len(info)
    assert kept_info == pytest.approx(0.10, abs=0.02)
