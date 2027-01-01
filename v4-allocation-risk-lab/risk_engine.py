"""Multi-asset portfolio risk and allocation analytics.

Input prices are a date-indexed DataFrame with one column per asset.
Weights are decimal portfolio weights keyed by asset name.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def validate_inputs(prices: pd.DataFrame, weights: dict[str, float]) -> tuple[pd.DataFrame, pd.Series]:
    if not isinstance(prices, pd.DataFrame) or prices.empty:
        raise ValueError("Price data must be a non-empty DataFrame.")
    if prices.columns.has_duplicates:
        raise ValueError("Asset columns must be unique.")
    if len(prices.columns) < 2:
        raise ValueError("At least two assets are required.")
    clean = prices.copy()
    clean.index = pd.to_datetime(clean.index, errors="coerce")
    if clean.index.isna().any():
        raise ValueError("All dates must be valid.")
    clean = clean.sort_index()
    if clean.index.has_duplicates:
        raise ValueError("Dates must be unique.")
    clean = clean.apply(pd.to_numeric, errors="coerce")
    if clean.isna().any().any() or (clean <= 0).any().any():
        raise ValueError("Prices must be positive numeric values with no missing cells.")
    if set(weights) != set(clean.columns):
        raise ValueError("Weights must be supplied for every asset and no others.")
    w = pd.Series(weights, dtype=float).reindex(clean.columns)
    if not np.isfinite(w.to_numpy()).all() or (w < 0).any():
        raise ValueError("Weights must be finite and non-negative.")
    if not np.isclose(w.sum(), 1.0, atol=1e-6):
        raise ValueError("Portfolio weights must sum to 1.00.")
    return clean, w


def portfolio_risk(prices: pd.DataFrame, weights: dict[str, float], periods: int = 252) -> dict:
    """Calculate portfolio risk and Euler volatility contribution by asset."""
    if periods <= 0:
        raise ValueError("Periods must be positive.")
    prices, w = validate_inputs(prices, weights)
    returns = prices.pct_change().dropna()
    if len(returns) < 2:
        raise ValueError("At least three price observations are required.")
    cov = returns.cov() * periods
    corr = returns.corr()
    cov_np = cov.to_numpy()
    w_np = w.to_numpy()
    variance = float(w_np @ cov_np @ w_np)
    volatility = float(np.sqrt(max(variance, 0.0)))
    if volatility <= 0:
        raise ValueError("Portfolio volatility must be greater than zero.")
    marginal = cov_np @ w_np / volatility
    component = w_np * marginal
    contribution_pct = component / volatility
    asset_vol = returns.std() * np.sqrt(periods)
    asset_summary = pd.DataFrame({
        "weight": w,
        "annualised_volatility": asset_vol,
        "marginal_contribution": marginal,
        "component_risk": component,
        "risk_contribution_pct": contribution_pct,
    })
    portfolio_returns = returns.mul(w, axis=1).sum(axis=1)
    growth = (1 + portfolio_returns).cumprod()
    drawdown = growth / growth.cummax() - 1
    annualised_return = float((1 + portfolio_returns).prod() ** (periods / len(portfolio_returns)) - 1)
    diversification_ratio = float((w * asset_vol).sum() / volatility)
    concentration = float((w ** 2).sum())
    return {
        "returns": returns,
        "portfolio_returns": portfolio_returns,
        "covariance": cov,
        "correlation": corr,
        "asset_summary": asset_summary,
        "portfolio_volatility": volatility,
        "annualised_return": annualised_return,
        "sharpe_ratio": float(portfolio_returns.mean() / portfolio_returns.std(ddof=1) * np.sqrt(periods)) if portfolio_returns.std(ddof=1) else np.nan,
        "max_drawdown": float(drawdown.min()),
        "diversification_ratio": diversification_ratio,
        "concentration_hhi": concentration,
        "growth": growth,
        "drawdown": drawdown,
    }
