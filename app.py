from datetime import date
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from risk_engine import calculate_returns, calculate_risk_metrics, rolling_volatility

st.set_page_config(page_title="FinSight Pro | Portfolio Intelligence", page_icon="📈", layout="wide")

@st.cache_data
def demo_data():
    rng = np.random.default_rng(27)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=253)
    market = rng.normal(0.00035, 0.009, len(dates))
    active = rng.normal(0.00012, 0.005, len(dates))
    portfolio = 100000 * np.cumprod(1 + 0.00025 + 0.82 * market + active)
    benchmark = 100000 * np.cumprod(1 + market)
    return pd.DataFrame({"date": dates, "portfolio_value": portfolio, "benchmark_value": benchmark})

st.title("FinSight Pro")
st.caption("Portfolio Intelligence · Performance and Risk Analytics")
with st.sidebar:
    st.header("Analysis settings")
    risk_free = st.number_input("Annual risk-free rate (%)", 0.0, 20.0, 4.0, 0.25) / 100
    confidence = st.selectbox("VaR confidence level", [90, 95, 99], index=1) / 100
    window = st.slider("Rolling volatility window (trading days)", 10, 60, 21)
    st.caption("Upload a CSV or explore synthetic demonstration data.")

upload = st.file_uploader("Upload portfolio history (CSV)", type=["csv"])
try:
    source = pd.read_csv(upload) if upload else demo_data()
    metrics = calculate_risk_metrics(source, risk_free, confidence)
    returns = calculate_returns(source)
    rolling = rolling_volatility(source, window)
except Exception as exc:
    st.error(f"Unable to analyse this file: {exc}")
    st.markdown("Expected columns: date, portfolio_value, and optionally benchmark_value.")
    st.stop()

st.caption("SYNTHETIC DEMO DATA" if upload is None else f"UPLOADED DATA · {upload.name}")
st.info("Demo figures are synthetic. Historical metrics are estimates, not forecasts.")
a,b,c,d = st.columns(4)
a.metric("Total return", f"{metrics['total_return']:.2%}")
b.metric("Annualised return", f"{metrics['annualised_return']:.2%}")
c.metric("Annualised volatility", f"{metrics['annualised_volatility']:.2%}")
d.metric("Maximum drawdown", f"{metrics['max_drawdown']:.2%}")
st.subheader("Risk-adjusted performance")
a,b,c,d = st.columns(4)
a.metric("Sharpe ratio", f"{metrics['sharpe_ratio']:.2f}" if np.isfinite(metrics["sharpe_ratio"]) else "N/A")
b.metric("Sortino ratio", f"{metrics['sortino_ratio']:.2f}" if np.isfinite(metrics["sortino_ratio"]) else "N/A")
a2 = f"Historical VaR ({confidence:.0%})"
b2 = f"Historical CVaR ({confidence:.0%})"
c.metric(a2, f"{metrics['historical_var']:.2%}")
d.metric(b2, f"{metrics['historical_cvar']:.2%}")
left,right = st.columns(2)
with left:
    st.subheader("Portfolio growth")
    fields = ["portfolio_value"] + (["benchmark_value"] if "benchmark_value" in source else [])
    fig = px.line(source, x="date", y=fields, labels={"value":"Value","date":"Date","variable":"Series"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Drawdown profile")
    dd = source[["date","portfolio_value"]].copy()
    dd["drawdown"] = dd.portfolio_value / dd.portfolio_value.cummax() - 1
    fig = px.area(dd, x="date", y="drawdown")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)
st.subheader(f"Rolling volatility · {window} days")
fig = px.line(rolling, x="date", y="rolling_volatility")
fig.update_yaxes(tickformat=".0%")
st.plotly_chart(fig, use_container_width=True)
if "benchmark_value" in source:
    x,y = st.columns(2)
    x.metric("Benchmark beta", f"{metrics['beta']:.2f}" if np.isfinite(metrics["beta"]) else "N/A")
    y.metric("Benchmark correlation", f"{metrics['benchmark_correlation']:.2f}" if np.isfinite(metrics["benchmark_correlation"]) else "N/A")
with st.expander("Methodology and interpretation"):
    st.markdown("Sharpe measures excess return per unit of total volatility. Sortino uses downside deviation. Maximum drawdown measures peak-to-trough decline. Historical VaR is a return quantile; CVaR averages observations in that tail. Beta measures sensitivity to benchmark returns.")
with st.expander("Validated source data"):
    st.dataframe(source, use_container_width=True, hide_index=True)
st.download_button("Download daily returns", returns.to_csv(index=False).encode(), "finsight_daily_returns.csv", "text/csv")
st.caption("Educational analytics only. Fees, taxes, cash-flow timing and corporate actions are not modelled.")
