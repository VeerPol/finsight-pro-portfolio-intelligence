import pandas as pd
import pytest
from risk_engine import calculate_returns, calculate_risk_metrics, max_drawdown, prepare_series, rolling_volatility

def sample():
    return pd.DataFrame({"date":pd.date_range("2026-01-01", periods=6),
        "portfolio_value":[100,110,105,120,118,130],
        "benchmark_value":[100,105,103,108,110,115]})

def test_return_calculation():
    result = calculate_returns(sample())
    assert result.iloc[0].portfolio_return == pytest.approx(0.10)
    assert "benchmark_return" in result

def test_max_drawdown():
    assert max_drawdown(pd.Series([100,120,90,110])) == pytest.approx(-0.25)

def test_risk_metrics_and_beta():
    result = calculate_risk_metrics(sample())
    assert result["observations"] == 5
    assert result["max_drawdown"] == pytest.approx(105/110-1)
    assert "historical_var" in result and "beta" in result

def test_duplicate_dates_rejected():
    data = sample()
    data.loc[1,"date"] = data.loc[0,"date"]
    with pytest.raises(ValueError, match="unique"):
        prepare_series(data)

def test_nonpositive_values_rejected():
    data = sample()
    data.loc[2,"portfolio_value"] = 0
    with pytest.raises(ValueError, match="greater than zero"):
        prepare_series(data)

def test_rolling_window_validation():
    with pytest.raises(ValueError, match="at least 2"):
        rolling_volatility(sample(), 1)

def test_confidence_validation():
    with pytest.raises(ValueError, match="between 0 and 1"):
        calculate_risk_metrics(sample(), confidence=1.0)
