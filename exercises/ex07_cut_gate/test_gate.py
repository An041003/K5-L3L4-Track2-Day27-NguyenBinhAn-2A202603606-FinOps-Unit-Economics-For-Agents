import pytest

from _loader import load_impl
from common.paths import data_path

m = load_impl("ex07_cut_gate", "gate")


def load(name):
    return m.load_json(data_path("ex07_cut_gate", name))


BASE, SLO = load("baseline.json"), load("slo.json")


def test_percentile_nearest_rank():
    values = list(range(20, 0, -1))  # chưa sắp xếp
    assert m.percentile(values, 95) == 19
    assert m.percentile(values, 50) == 10
    assert m.percentile(values, 100) == 20
    assert m.percentile([5], 50) == 5
    with pytest.raises(ValueError):
        m.percentile([], 95)
    with pytest.raises(ValueError):
        m.percentile([1, 2], 0)


@pytest.mark.parametrize("name, passed, reasons", [
    ("cut_cascade_th06.json", True, []),
    ("cut_haiku_only.json", False, ["eval_below_min", "eval_regression"]),
    ("cut_scale_to_zero.json", False, ["latency_p95", "ttft_p95"]),
    ("cut_prefix_order_id_first.json", False, ["no_savings"]),
])
def test_validate_cut_candidates(name, passed, reasons):
    assert m.validate_cut(BASE, load(name), SLO) == (passed, reasons)


def test_equal_cost_is_not_a_saving():
    same = dict(BASE, name="no change")
    assert m.validate_cut(BASE, same, SLO) == (False, ["no_savings"])


def test_cli_exit_codes(capsys):
    base = str(data_path("ex07_cut_gate", "baseline.json"))
    assert m.main([base, str(data_path("ex07_cut_gate", "cut_cascade_th06.json"))]) == 0
    assert m.main([base, str(data_path("ex07_cut_gate", "cut_scale_to_zero.json"))]) == 1
    out = capsys.readouterr().out
    assert "PASS" in out and "ttft_p95" in out
