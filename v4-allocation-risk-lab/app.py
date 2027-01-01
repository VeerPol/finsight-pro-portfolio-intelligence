from __future__ import annotations

import io
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from risk_engine import portfolio_risk

st.set_page_config(page_title="FinSight Allocation Lab", page_icon="📊", layout="wide")
st.title("FinSight Allocation Lab")
st.caption("Multi-asset allocation, correlation and portfolio risk attribution")

@st.cache_data
def demo_prices():
    rng = np.random.default_rng(41)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=504)
    names = ["US_Equity", "Gov_Bonds", "Gold", "REITs"]
    annual_mu = np.array([0.085, 0.032, 0.045, 0.065]) / 252
    annual_vol = np.array([0.17, 0.055, 0.13, 0.19]) / np.sqrt(252)
    corr = np.array([[1, -.18, .05, .62], [-.18, 1, .12, -.12], [.05, .12, 1, .08], [.62, -.12, .08, 1]])
    cov = np.outer(annual_vol, annual_vol) * corr
    daily = rng.multivariate_normal(annual_mu, cov, len(dates))
    return pd.DataFrame(100 * np.cumprod(1 + daily, axis=0), index=dates, columns=names)

st.sidebar.header("Data")
upload = st.sidebar.file_uploader("Upload asset prices CSV", type="csv")
if upload:
    raw = pd.read_csv(upload)
    if "date" not in raw.columns:
        st.error("CSV must contain a 'date' column and one price column per asset.")
        st.stop()
    prices = raw.set_index("date")
else:
    prices = demo_prices()
    st.sidebar.info("Showing reproducible synthetic demonstration data.")

st.sidebar.header("Target allocation")
default_weights = {"US_Equity": 0.45, "Gov_Bonds": 0.30, "Gold": 0.15, "REITs": 0.10}
weights = {}
for asset in prices.columns:
    weights[asset] = st.sidebar.number_input(
        f"{asset} (%)", min_value=0.0, max_value=100.0,
        value=float(default_weights.get(asset, 0.0) * 100), step=1.0
    ) / 100
total = sum(weights.values())
st.sidebar.metric("Total allocation", f"{total:.1%}")
if not np.isclose(total, 1.0, atol=1e-6):
    st.warning("Adjust allocations so the total equals 100%.")
    st.stop()

try:
    result = portfolio_risk(prices, weights)
except Exception as exc:
    st.error(f"Unable to calculate portfolio risk: {exc}")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Annualised volatility", f"{result['portfolio_volatility']:.2%}")
b.metric("Annualised return", f"{result['annualised_return']:.2%}")
c.metric("Sharpe ratio", f"{result['sharpe_ratio']:.2f}")
d.metric("Maximum drawdown", f"{result['max_drawdown']:.2%}")

left, right = st.columns(2)
with left:
    st.subheader("Portfolio growth")
    st.plotly_chart(px.line(result["growth"], title="Growth of 1.00 invested", labels={"value":"Portfolio value","index":"Date"}), use_container_width=True)
with right:
    st.subheader("Risk contribution")
    risk_chart = result["asset_summary"].reset_index(names="asset")
    st.plotly_chart(px.bar(risk_chart, x="asset", y="risk_contribution_pct", title="Share of total portfolio volatility", labels={"risk_contribution_pct":"Risk contribution"}), use_container_width=True)

st.subheader("Allocation and asset-level risk")
summary = result["asset_summary"].reset_index(names="asset")
summary["weight"] = summary["weight"].map(lambda x: f"{x:.1%}")
summary["annualised_volatility"] = summary["annualised_volatility"].map(lambda x: f"{x:.1%}")
summary["risk_contribution_pct"] = summary["risk_contribution_pct"].map(lambda x: f"{x:.1%}")
summary["component_risk"] = summary["component_risk"].map(lambda x: f"{x:.2%}")
st.dataframe(summary, hide_index=True, use_container_width=True)

x, y, z = st.columns(3)
x.metric("Diversification ratio", f"{result['diversification_ratio']:.2f}x")
y.metric("Weight concentration (HHI)", f"{result['concentration_hhi']:.3f}")
z.metric("Assets", str(len(prices.columns)))

left, right = st.columns(2)
with left:
    st.plotly_chart(px.imshow(result["correlation"], text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu", title="Asset return correlation"), use_container_width=True)
with right:
    st.plotly_chart(px.area(result["drawdown"], title="Portfolio drawdown", labels={"value":"Drawdown","index":"Date"}), use_container_width=True)

st.subheader("Methodology")
st.markdown("""
- Annualised covariance: daily return covariance multiplied by 252.
- Portfolio volatility: square root of **wᵀΣw**.
- Component risk: each asset's weight multiplied by its marginal contribution to portfolio volatility.
- Risk contribution: component risk divided by total portfolio volatility (contributions sum to 100%, subject to rounding).
- Diversification ratio: weighted average standalone asset volatility divided by portfolio volatility.
- HHI: sum of squared portfolio weights; higher values indicate greater weight concentration.
""")
st.caption("Educational analytics only. Demonstration prices are synthetic; historical risk statistics do not predict future performance.")
csv_out = result["asset_summary"].to_csv().encode("utf-8")
st.download_button("Download asset risk attribution", csv_out, "asset-risk-attribution.csv", "text/csv")
