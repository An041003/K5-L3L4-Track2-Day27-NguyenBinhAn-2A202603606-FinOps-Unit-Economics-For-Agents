import pytest

from _loader import load_impl

m = load_impl("ex02_attribution", "attribution")
LOGS = m.load_spend_logs()
BY_ID = {lg["request_id"]: lg for lg in LOGS}


def test_parse_tags():
    assert m.parse_tags(["feature:summary", "env:prod"]) == {"feature": "summary", "env": "prod"}
    assert m.parse_tags(["broken-tag", "x:", ":y", "note:a:b"]) == {"note": "a:b"}
    assert m.parse_tags(None) == {}


def test_missing_required_tags():
    assert m.missing_required_tags(BY_ID["req-001"]) == []
    assert m.missing_required_tags(BY_ID["req-007"]) == ["user_id"]
    assert m.missing_required_tags(BY_ID["req-008"]) == ["feature"]
    assert m.missing_required_tags({"user": "", "request_tags": [], "model": None}) == [
        "user_id", "feature", "model"]


def test_focus_row_shape():
    row = m.to_focus_row(BY_ID["req-005"])
    assert row["ChargePeriodStart"] == "2026-12-01T10:30:00Z"
    assert row["ProviderName"] == "Anthropic"
    assert row["ServiceName"] == "claude-opus-5-5"
    assert row["ConsumedQuantity"] == 12_000
    assert row["ConsumedUnit"] == "Tokens"
    assert row["BilledCost"] == pytest.approx(0.08)
    assert row["Tags"] == {"user_id": "u_004", "feature": "contract_review",
                           "tenant": "lawfirm", "env": "prod"}


def test_focus_tenant_falls_back_to_team_id():
    assert m.to_focus_row(BY_ID["req-010"])["Tags"]["tenant"] == "lawfirm"
    assert m.to_focus_row(BY_ID["req-012"])["Tags"]["tenant"] is None


def _parse_table(md: str):
    rows = []
    for line in md.strip().splitlines()[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    return rows


def test_showback_by_tenant_prod_only():
    rows = [m.to_focus_row(lg) for lg in LOGS]
    md = m.showback_markdown(rows, by="tenant")
    lines = md.strip().splitlines()
    assert lines[0] == "| tenant | Cost (USD) | Share |"
    assert lines[1] == "|---|---:|---:|"
    assert lines[2] == "| acme | $0.1320 | 40.8% |"
    table = _parse_table(md)
    assert [r[0] for r in table] == ["acme", "lawfirm", "startup_x", "(untagged)", "**Tổng**"]
    assert "internal" not in md  # dev đã bị loại
    total = float(table[-1][1].strip("*$"))
    assert total == pytest.approx(0.32375, abs=1e-4)


def test_showback_by_feature_has_untagged_bucket():
    rows = [m.to_focus_row(lg) for lg in LOGS]
    table = _parse_table(m.showback_markdown(rows, by="feature"))
    costs = {r[0]: float(r[1].strip("*$")) for r in table}
    assert costs["summary"] == pytest.approx(0.129)
    assert costs["(untagged)"] == pytest.approx(0.018)
    assert costs["faq_bot"] == pytest.approx(0.0038, abs=1e-4)


def test_showback_all_envs():
    rows = [m.to_focus_row(lg) for lg in LOGS]
    md = m.showback_markdown(rows, by="tenant", only_prod=False)
    assert "internal" in md


def test_untagged_share():
    assert m.untagged_share(LOGS) == pytest.approx(0.01875 / 0.32375)
    assert m.untagged_share([]) == 0.0
