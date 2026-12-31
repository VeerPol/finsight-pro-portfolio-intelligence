"""FinSight Pro portfolio risk analytics engine."""
import numpy as np
import pandas as pd

TRADING_DAYS = 252

def prepare_series(data):
    required = ["date", "portfolio_value"]
    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    frame = data.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["portfolio_value"] = pd.to_numeric(frame["portfolio_value"], errors="coerce")
    if "benchmark_value" in frame:
        frame["benchmark_value"] = pd.to_numeric(frame["benchmark_value"], errors="coerce")
    frame = frame.dropna(subset=["date", "portfolio_value"]).sort_values("date")
    if frame["date"].duplicated().any():
        raise ValueError("Dates must be unique.")
    if (frame["portfolio_value"] <= 0).any():
        raise ValueError("Portfolio values must be greater than zero.")
    if "benchmark_value" in frame:
        frame = frame.dropna(subset=["benchmark_value"])
        if (frame["benchmark_value"] <= 0).any():
            raise ValueError("Benchmark values must be greater than zero.")
    if len(frame) < 3:
        raise ValueError("At least three valid observations are required.")
    return frame.reset_index(drop=True)

def calculate_returns(data):
    frame = prepare_series(data)
    out = pd.DataFrame({"date": frame["date"]})
    out["portfolio_return"] = frame["portfolio_value"].pct_change()
    if "benchmark_value" in frame:
        out["benchmark_return"] = frame["benchmark_value"].pct_change()
    return out.dropna().reset_index(drop=True)

def max_drawdown(values):
    values = pd.to_numeric(values, errors="coerce").dropna()
    if values.empty:
        return float("nan")
    return float((values / values.cummax() - 1).min())

def calculate_risk_metrics(data, risk_free_rate=0.04, confidence=0.95):
    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1.")
    frame = prepare_series(data)
    returns = calculate_returns(frame)
    r = returns["portfolio_return"].astype(float)
    std = float(r.std(ddof=1))
    daily_rf = (1 + risk_free_rate) ** (1 / TRADING_DAYS) - 1
    excess = r - daily_rf
    vol = std * np.sqrt(TRADING_DAYS)
    annual_return = float((frame.portfolio_value.iloc[-1] / frame.portfolio_value.iloc[0]) ** (TRADING_DAYS / len(r)) - 1)
    sharpe = float(excess.mean() / std * np.sqrt(TRADING_DAYS)) if std > 0 else float("nan")
    downside = excess[excess < 0]
    downside_dev = float(np.sqrt((downside ** 2).mean()) * np.sqrt(TRADING_DAYS)) if not downside.empty else 0.0
    sortino = float(excess.mean() * TRADING_DAYS / downside_dev) if downside_dev > 0 else float("nan")
    cutoff = float(r.quantile(1 - confidence))
    tail = r[r <= cutoff]
    beta, corr = float("nan"), float("nan")
    if "benchmark_return" in returns:
        aligned = returns[["portfolio_return", "benchmark_return"]].dropna()
        variance = aligned.benchmark_return.var(ddof=1)
        if variance > 0:
            beta = float(aligned.portfolio_return.cov(aligned.benchmark_return) / variance)
        corr = float(aligned.portfolio_return.corr(aligned.benchmark_return))
    return {
        "observations": int(len(r)),
        "total_return": float(frame.portfolio_value.iloc[-1] / frame.portfolio_value.iloc[0] - 1),
        "annualised_return": annual_return,
        "annualised_volatility": float(vol),
        "sharpe_ratio": sharpe,
        "sortino_ratio": sortino,
        "max_drawdown": max_drawdown(frame.portfolio_value),
        "historical_var": float(-cutoff),
        "historical_cvar": float(-tail.mean()) if not tail.empty else float("nan"),
        "beta": beta,
        "benchmark_correlation": corr,
    }

def rolling_volatility(data, window=21):
    if window < 2:
        raise ValueError("Window must be at least 2.")
    out = calculate_returns(data)
    out["rolling_volatility"] = out["portfolio_return"].rolling(window).std() * np.sqrt(TRADING_DAYS)
    return out
