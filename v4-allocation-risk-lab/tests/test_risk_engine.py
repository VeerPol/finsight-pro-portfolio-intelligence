import numpy as np
import pandas as pd
import pytest

from risk_engine import portfolio_risk, validate_inputs


@pytest.fixture
def prices():
    idx = pd.date_range("2024-01-01", periods=80, freq="B")
    x = np.arange(80)
    return pd.DataFrame({
        "Equity": 100 * np.exp(0.0005 * x + 0.008 * np.sin(x / 3)),
        "Bonds": 100 * np.exp(0.0002 * x + 0.003 * np.cos(x / 4)),
        "Gold": 100 * np.exp(0.0003 * x + 0.005 * np.sin(x / 5)),
    }, index=idx)


def test_risk_contributions_sum_to_one(prices):
    out = portfolio_risk(prices, {"Equity": .5, "Bonds": .3, "Gold": .2})
    assert out["asset_summary"]["risk_contribution_pct"].sum() == pytest.approx(1.0)


def test_covariance_is_symmetric(prices):
    out = portfolio_risk(prices, {"Equity": .5, "Bonds": .3, "Gold": .2})
    assert np.allclose(out["covariance"], out["covariance"].T)


def test_weights_must_sum_to_one(prices):
    with pytest.raises(ValueError, match="sum to 1"):
        validate_inputs(prices, {"Equity": .5, "Bonds": .3, "Gold": .3})


def test_negative_weights_rejected(prices):
    with pytest.raises(ValueError, match="non-negative"):
        validate_inputs(prices, {"Equity": .8, "Bonds": .3, "Gold": -.1})


def test_duplicate_dates_rejected(prices):
    bad = prices.copy()
    bad.index = [pd.Timestamp("2024-01-01")] * len(bad)
    with pytest.raises(ValueError, match="unique"):
        validate_inputs(bad, {"Equity": .5, "Bonds": .3, "Gold": .2})


def test_missing_price_rejected(prices):
    bad = prices.copy()
    bad.iloc[3, 0] = np.nan
    with pytest.raises(ValueError, match="missing"):
        validate_inputs(bad, {"Equity": .5, "Bonds": .3, "Gold": .2})


def test_diversification_ratio_positive(prices):
    out = portfolio_risk(prices, {"Equity": .5, "Bonds": .3, "Gold": .2})
    assert out["diversification_ratio"] > 0
