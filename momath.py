import warnings
warnings.filterwarnings("ignore")

from datetime import date, timedelta
import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf

# ---------------------------------------------------------------------
# Page configuration and visual styling
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="NSE Stock Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');

    :root {
        --ink: #17233b;
        --muted: #718096;
        --line: #e7edf4;
        --surface: #ffffff;
        --canvas: #f4f7fb;
        --blue: #315efb;
        --teal: #0d9488;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: var(--canvas); color: var(--ink); }
    [data-testid="stAppViewContainer"] > .main { background: var(--canvas); }
    [data-testid="stHeader"] { background: rgba(244,247,251,.92); }
    .block-container { max-width: 1500px; padding-top: 1.5rem; padding-bottom: 3rem; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #fbfcff;
        border-right: 1px solid #e5ebf3;
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.25rem .9rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
        font-family: 'Manrope', sans-serif; color: #1b2b4b;
        font-size: 1.22rem; letter-spacing: -.4px; margin-bottom: .15rem;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color: #8793a7; text-transform: uppercase; font-size: .68rem;
        font-weight: 800; letter-spacing: 1.3px; margin: 1rem 0 .5rem;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: .25rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 9px; padding: .48rem .65rem; color: #52617a;
        transition: all .15s ease; border: 1px solid transparent;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #edf2ff; border-color: #dce5ff; color: #2449d8; font-weight: 700;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section {
        background: #fff; border: 1px dashed #cbd5e1; border-radius: 12px;
    }

    /* Header and section hierarchy */
    .dashboard-hero {
        position: relative; overflow: hidden; padding: 1.55rem 1.8rem;
        border: 1px solid #e2eaf5; border-radius: 18px; margin: .2rem 0 1rem;
        background: linear-gradient(115deg, #ffffff 0%, #f2f6ff 62%, #eafaf8 100%);
        box-shadow: 0 5px 18px rgba(34, 56, 95, .045);
    }
    .dashboard-hero:after {
        content: ''; position: absolute; width: 210px; height: 210px;
        right: -65px; top: -115px; border-radius: 50%;
        background: rgba(49,94,251,.07);
    }
    .hero-kicker { color: #315efb; text-transform: uppercase; letter-spacing: 1.8px;
        font-size: .67rem; font-weight: 800; margin-bottom: .45rem; }
    .dashboard-hero h1 {
        font-family: 'Manrope', sans-serif; font-size: clamp(1.55rem, 3vw, 2.15rem);
        line-height: 1.2; letter-spacing: -1px; color: #17233b; margin: 0;
    }
    .dashboard-hero p { color: #697991; font-size: .93rem; margin: .55rem 0 0; }
    h2, h3 { color: #1b2b49 !important; font-family: 'Manrope', sans-serif !important; letter-spacing: -.35px; }
    h3 { font-size: 1.12rem !important; margin-top: 1.25rem !important; }
    [data-testid="stCaptionContainer"] { color: #8491a5; }

    /* KPI cards */
    [data-testid="stMetric"] {
        background: #fff; border: 1px solid var(--line); border-radius: 14px;
        padding: 1rem 1.1rem; min-height: 112px;
        box-shadow: 0 3px 12px rgba(26, 45, 78, .035);
    }
    [data-testid="stMetricLabel"] { color: #7b879a; font-size: .78rem; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #17233b; font-family: 'Manrope', sans-serif; font-size: 1.55rem; }
    [data-testid="stMetricDelta"] { font-size: .78rem; }

    /* Inputs, tabs, buttons and data */
    .stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
        border-radius: 9px; border-color: #dce4ee; background: #fff;
    }
    .stTextInput input, .stNumberInput input { border-radius: 9px; }
    div[data-testid="stTabs"] button {
        color: #697991; font-weight: 600; padding: .65rem 1rem;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #315efb; border-bottom-color: #315efb;
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 9px; border: 1px solid #dce5f2; font-weight: 700;
        background: #fff; color: #29436e; transition: all .15s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: #315efb; color: #2449d8; background: #f5f7ff;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid #e5ebf3; border-radius: 12px; overflow: hidden;
    }
    [data-testid="stAlert"] { border-radius: 11px; }
    hr { border-color: #e5ebf3; }
    </style>
    """,
    unsafe_allow_html=True,
)

TICKERS = [
    "RELIANCE.NS", "HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS",
    "TCS.NS", "INFY.NS", "BHARTIARTL.NS", "LT.NS",
    "BAJFINANCE.NS", "HINDUNILVR.NS",
]
NAMES = {
    "RELIANCE.NS": "Reliance Industries",
    "HDFCBANK.NS": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "SBIN.NS": "State Bank of India",
    "TCS.NS": "Tata Consultancy Services",
    "INFY.NS": "Infosys",
    "BHARTIARTL.NS": "Bharti Airtel",
    "LT.NS": "Larsen & Toubro",
    "BAJFINANCE.NS": "Bajaj Finance",
    "HINDUNILVR.NS": "Hindustan Unilever",
}
MODELS = ["Random Walk", "GBM", "Ornstein-Uhlenbeck", "Poisson Jump-Diffusion"]
PLOT_TEMPLATE = "plotly_white"


# ---------------------------------------------------------------------
# Data acquisition and preparation
# ---------------------------------------------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def download_market_data(period: str) -> pd.DataFrame:
    frames = []
    for ticker in TICKERS:
        try:
            raw = yf.download(
                ticker, period=period, interval="1d",
                auto_adjust=True, progress=False, threads=False,
            )
            if raw is None or raw.empty:
                continue
            if isinstance(raw.columns, pd.MultiIndex):
                raw.columns = raw.columns.get_level_values(0)
            raw = raw.rename_axis("Date").reset_index()
            required = ["Date", "Open", "High", "Low", "Close", "Volume"]
            for col in required:
                if col not in raw.columns:
                    raw[col] = np.nan
            raw = raw[required].copy()
            raw["Ticker"] = ticker
            frames.append(raw)
        except Exception:
            continue
    if not frames:
        return pd.DataFrame()
    result = pd.concat(frames, ignore_index=True)
    result["Date"] = pd.to_datetime(result["Date"]).dt.tz_localize(None)
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        result[col] = pd.to_numeric(result[col], errors="coerce")
    return result.dropna(subset=["Date", "Close"]).sort_values(["Ticker", "Date"])


def normalize_uploaded_csv(uploaded) -> pd.DataFrame:
    raw = pd.read_csv(uploaded)
    raw.columns = [str(c).strip() for c in raw.columns]
    lower = {c.lower(): c for c in raw.columns}
    date_col = next((lower[k] for k in ["date", "datetime"] if k in lower), None)
    ticker_col = next((lower[k] for k in ["ticker", "symbol", "company"] if k in lower), None)
    close_col = lower.get("close")
    if not all([date_col, ticker_col, close_col]):
        raise ValueError("CSV must contain Date, Ticker (or Symbol/Company), and Close columns.")
    out = pd.DataFrame({
        "Date": pd.to_datetime(raw[date_col], errors="coerce"),
        "Ticker": raw[ticker_col].astype(str).str.upper(),
        "Close": pd.to_numeric(raw[close_col], errors="coerce"),
    })
    for col in ["Open", "High", "Low", "Volume"]:
        source = lower.get(col.lower())
        out[col] = pd.to_numeric(raw[source], errors="coerce") if source else np.nan
    out["Date"] = pd.to_datetime(out["Date"], errors="coerce").dt.tz_localize(None)
    return out.dropna(subset=["Date", "Ticker", "Close"]).sort_values(["Ticker", "Date"])


def make_wide(data: pd.DataFrame, field: str = "Close") -> pd.DataFrame:
    return data.pivot_table(index="Date", columns="Ticker", values=field, aggfunc="last").sort_index()


def calculate_features(data: pd.DataFrame):
    close = make_wide(data, "Close").dropna(how="all")
    open_prices = make_wide(data, "Open")
    daily_returns = close.pct_change(fill_method=None)
    log_returns = np.log(close / close.shift(1)).replace([np.inf, -np.inf], np.nan)
    rolling20 = log_returns.rolling(20).std() * np.sqrt(252)
    rolling50 = log_returns.rolling(50).std() * np.sqrt(252)
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    log_prices = np.log(close.where(close > 0))
    ou_variable = log_prices - log_prices.rolling(20).mean()
    jumps = {}
    for ticker in log_returns:
        r = log_returns[ticker].dropna()
        jumps[ticker] = r[(r - r.mean()).abs() > 3 * r.std()] if len(r) else pd.Series(dtype=float)
    return close, open_prices, daily_returns, log_returns, rolling20, rolling50, ma20, ma50, ou_variable, jumps


def estimate_parameters(log_returns, ou_variable, jumps):
    params = pd.DataFrame(index=log_returns.columns)
    daily_mean, daily_std = log_returns.mean(), log_returns.std()
    params["RW_Mean_Daily_Return"] = daily_mean
    params["RW_Daily_Volatility"] = daily_std
    params["GBM_Annual_Drift"] = 252 * daily_mean + 0.5 * daily_std.pow(2) * 252
    params["GBM_Annual_Volatility"] = daily_std * np.sqrt(252)
    params["OU_Theta"] = np.nan
    params["OU_Long_Term_Mean"] = np.nan
    params["OU_Annual_Volatility"] = np.nan
    dt = 1 / 252
    for ticker in ou_variable.columns:
        x = ou_variable[ticker].dropna().to_numpy()
        if len(x) < 35:
            continue
        x_prev, x_now = x[:-1], x[1:]
        b, a = np.polyfit(x_prev, x_now, 1)
        if 0 < b < 1:
            theta = -np.log(b) / dt
            long_mean = a / (1 - b)
            residuals = x_now - (a + b * x_prev)
            residual_std = np.std(residuals, ddof=2)
            eta = residual_std * np.sqrt(2 * theta / (1 - b**2))
            params.loc[ticker, ["OU_Theta", "OU_Long_Term_Mean", "OU_Annual_Volatility"]] = [theta, long_mean, eta]
    params["Jump_Rate_Per_Year"] = np.nan
    params["Jump_Mean_Log_Return"] = np.nan
    params["Jump_Std_Log_Return"] = np.nan
    params["Potential_Jump_Count"] = 0
    for ticker in log_returns.columns:
        r = log_returns[ticker].dropna()
        j = jumps.get(ticker, pd.Series(dtype=float))
        years = len(r) / 252
        params.loc[ticker, "Jump_Rate_Per_Year"] = len(j) / years if years else np.nan
        params.loc[ticker, "Potential_Jump_Count"] = len(j)
        if len(j):
            params.loc[ticker, "Jump_Mean_Log_Return"] = j.mean()
            params.loc[ticker, "Jump_Std_Log_Return"] = j.std()
    return params


def create_simulations(ticker, last_price, params, ou_variable, n_sims, n_days, seed):
    p = params.loc[ticker]
    rng = np.random.default_rng(seed)
    result = {}
    mu = float(p["RW_Mean_Daily_Return"])
    sigma = float(p["RW_Daily_Volatility"])
    sigma = max(sigma, 0.0)
    shocks = rng.normal(mu, sigma, size=(n_sims, n_days))
    result["Random Walk"] = np.column_stack([np.full(n_sims, last_price), last_price * np.exp(np.cumsum(shocks, axis=1))])

    drift = float(p["GBM_Annual_Drift"])
    vol = max(float(p["GBM_Annual_Volatility"]), 0.0)
    z = rng.normal(size=(n_sims, n_days))
    inc = (drift - 0.5 * vol**2) / 252 + vol / np.sqrt(252) * z
    result["GBM"] = np.column_stack([np.full(n_sims, last_price), last_price * np.exp(np.cumsum(inc, axis=1))])

    theta, long_mean, ou_vol = p["OU_Theta"], p["OU_Long_Term_Mean"], p["OU_Annual_Volatility"]
    if np.all(np.isfinite([theta, long_mean, ou_vol])) and theta > 0 and ou_vol >= 0:
        x = ou_variable[ticker].dropna()
        if len(x):
            x0 = float(x.iloc[-1])
            decay = np.exp(-theta / 252)
            innovation_sd = ou_vol * np.sqrt((1 - decay**2) / (2 * theta))
            x_paths = np.zeros((n_sims, n_days + 1))
            x_paths[:, 0] = x0
            for day in range(1, n_days + 1):
                x_paths[:, day] = long_mean + (x_paths[:, day-1] - long_mean) * decay + innovation_sd * rng.normal(size=n_sims)
            result["Ornstein-Uhlenbeck"] = last_price * np.exp(x_paths - x0)

    jump_rate = max(float(p["Jump_Rate_Per_Year"]) if np.isfinite(p["Jump_Rate_Per_Year"]) else 0, 0)
    jump_mean = float(p["Jump_Mean_Log_Return"]) if np.isfinite(p["Jump_Mean_Log_Return"]) else 0
    jump_std = float(p["Jump_Std_Log_Return"]) if np.isfinite(p["Jump_Std_Log_Return"]) else 0
    adjusted_mu = mu - jump_rate * jump_mean / 252
    diffusion = rng.normal(adjusted_mu, sigma, size=(n_sims, n_days))
    counts = rng.poisson(jump_rate / 252, size=(n_sims, n_days))
    jump_sizes = rng.normal(jump_mean, jump_std if np.isfinite(jump_std) else 0, size=(n_sims, n_days))
    result["Poisson Jump-Diffusion"] = np.column_stack([np.full(n_sims, last_price), last_price * np.exp(np.cumsum(diffusion + counts * jump_sizes, axis=1))])
    return result


def backtest_one_ticker(group: pd.DataFrame):
    stock = group.sort_values("Date").reset_index(drop=True).copy()
    if stock["Open"].notna().sum() < 35 or stock["Close"].notna().sum() < 35:
        return pd.DataFrame()
    stock["Overnight_Return"] = np.log(stock["Open"] / stock["Close"].shift(1))
    stock["Intraday_Return"] = np.log(stock["Close"] / stock["Open"])
    split = int(len(stock) * 0.8)
    rows = []
    for i in range(split, len(stock)):
        previous = stock.iloc[:i]
        overnight = previous["Overnight_Return"].replace([np.inf, -np.inf], np.nan).dropna().tail(504)
        intraday = previous["Intraday_Return"].replace([np.inf, -np.inf], np.nan).dropna().tail(504)
        if len(overnight) < 30 or len(intraday) < 30:
            continue
        prev_close = float(stock.loc[i-1, "Close"])
        pred_open = prev_close * np.exp(overnight.median())
        pred_close = pred_open * np.exp(intraday.median())
        actual = stock.iloc[i]
        rows.append({
            "Date": actual["Date"], "Actual_Open": actual["Open"], "Predicted_Open": pred_open,
            "Actual_Close": actual["Close"], "Predicted_Close": pred_close,
        })
    return pd.DataFrame(rows)


def metrics_table(backtest: pd.DataFrame):
    rows = []
    for ticker, group in backtest.groupby("Ticker"):
        row = {"Ticker": ticker}
        for label, actual, pred in [
            ("Open", "Actual_Open", "Predicted_Open"),
            ("Close", "Actual_Close", "Predicted_Close"),
        ]:
            err = group[actual] - group[pred]
            row[f"{label}_MAE"] = np.mean(np.abs(err))
            row[f"{label}_RMSE"] = np.sqrt(np.mean(err**2))
            row[f"{label}_MAPE_%"] = np.mean(np.abs(err / group[actual].replace(0, np.nan))) * 100
        rows.append(row)
    return pd.DataFrame(rows)


def inr(value):
    return f"₹{value:,.2f}" if pd.notna(value) else "—"


def style_chart(fig, height=430):
    fig.update_layout(
        template=PLOT_TEMPLATE, height=height, paper_bgcolor="white",
        plot_bgcolor="white", font=dict(color="#1f2937"),
        margin=dict(l=15, r=15, t=45, b=15), legend=dict(orientation="h", y=1.12),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#e5e7eb", zerolinecolor="#cbd5e1")
    fig.update_yaxes(showgrid=True, gridcolor="#e5e7eb", zerolinecolor="#cbd5e1")
    return fig


# ---------------------------------------------------------------------
# Sidebar: data controls and navigation
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📈 NSE Analytics")
    st.caption("Quantitative market research workspace")
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Stock Explorer", "Risk & Returns", "Model Parameters", "Monte Carlo Lab", "Backtesting", "Downloads"],
        label_visibility="visible",
    )
    st.divider()
    period = st.selectbox("Historical data period", ["1y", "2y", "5y", "10y", "max"], index=2)
    uploaded = st.file_uploader("Or upload historical CSV", type=["csv"], help="Expected columns: Date, Ticker, Close. Open is needed for backtesting.")
    refresh = st.button("↻ Refresh market data", use_container_width=True)
    if refresh:
        download_market_data.clear()
    st.divider()
    st.caption("Source: Yahoo Finance via yfinance")
    st.caption("Prices are adjusted historical data in INR where supplied by the exchange.")


# ---------------------------------------------------------------------
# Load dataset and compute all core features once
# ---------------------------------------------------------------------
try:
    if uploaded is not None:
        market = normalize_uploaded_csv(uploaded)
        data_source = "Uploaded CSV"
    else:
        with st.spinner("Loading NSE historical prices from Yahoo Finance…"):
            market = download_market_data(period)
        data_source = "Yahoo Finance"
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

if market.empty:
    st.error("No market data was returned. Check your internet connection or upload a CSV with Date, Ticker and Close columns.")
    st.stop()

available = [t for t in TICKERS if t in market["Ticker"].unique()]
available += [t for t in market["Ticker"].unique() if t not in available]
if not available:
    st.error("No valid ticker data found.")
    st.stop()

(close, open_prices, daily_returns, log_returns, rolling20, rolling50,
 ma20, ma50, ou_variable, jumps) = calculate_features(market)
params = estimate_parameters(log_returns, ou_variable, jumps)
latest = close.ffill().iloc[-1]
previous = close.ffill().iloc[-2] if len(close) > 1 else latest
last_date = close.dropna(how="all").index.max()
first_date = close.dropna(how="all").index.min()
company_labels = {t: f"{NAMES.get(t, t)} ({t})" for t in available}

st.markdown(
    """
    <div class="dashboard-hero">
      <div class="hero-kicker">NSE · Quantitative research workspace</div>
      <h1>Indian Stock Market Analytics</h1>
      <p>Track market performance, understand risk, explore stochastic models and test price scenarios.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(f"●  {data_source}  |  Period available: {first_date:%d %b %Y} – {last_date:%d %b %Y}  •  Last observation: {last_date:%d %b %Y}  •  Refresh cache: 15 minutes")

# ---------------------------------------------------------------------
# Page: Overview
# ---------------------------------------------------------------------
if page == "Overview":
    st.subheader("Market overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Companies tracked", f"{len(available)} / 10")
    c2.metric("Latest market date", last_date.strftime("%d %b %Y"))
    c3.metric("Historical observations", f"{len(close):,}")
    valid_returns = log_returns.iloc[-1].dropna()
    c4.metric("Positive daily returns", f"{(valid_returns > 0).sum()} / {len(valid_returns)}")
    st.markdown("### Latest stock snapshot")
    snapshot = []
    for ticker in available:
        price = latest.get(ticker, np.nan)
        prev = previous.get(ticker, np.nan)
        change = (price / prev - 1) * 100 if pd.notna(price) and pd.notna(prev) and prev else np.nan
        snapshot.append({"Company": NAMES.get(ticker, ticker), "Ticker": ticker, "Last Close (₹)": price, "Daily Change (%)": change, "Annual Volatility (%)": params.loc[ticker, "RW_Daily_Volatility"] * np.sqrt(252) * 100 if ticker in params.index else np.nan})
    snap = pd.DataFrame(snapshot)
    st.dataframe(
        snap.style.format({"Last Close (₹)": "₹{:,.2f}", "Daily Change (%)": "{:+.2f}%", "Annual Volatility (%)": "{:.2f}%"}),
        use_container_width=True, hide_index=True,
    )
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown("### Normalised price performance")
        selected = st.multiselect("Companies", available, default=available[:5], format_func=lambda x: company_labels[x], key="overview_multi")
        if selected:
            norm = close[selected].div(close[selected].iloc[0]).mul(100)
            fig = go.Figure()
            for ticker in selected:
                fig.add_trace(go.Scatter(x=norm.index, y=norm[ticker], name=NAMES.get(ticker, ticker), mode="lines"))
            fig.update_layout(title="Growth of ₹100 (base = first available date)", yaxis_title="Indexed value")
            st.plotly_chart(style_chart(fig), use_container_width=True)
    with right:
        st.markdown("### Annualised volatility")
        vol = (log_returns.std() * np.sqrt(252) * 100).dropna().sort_values()
        fig = go.Figure(go.Bar(x=vol.values, y=[NAMES.get(t, t) for t in vol.index], orientation="h"))
        fig.update_layout(title="Historical annualised volatility", xaxis_title="Volatility (%)")
        st.plotly_chart(style_chart(fig), use_container_width=True)
    st.info("This dashboard is for educational and analytical purposes. Historical returns and simulated scenarios do not guarantee future performance.")


# ---------------------------------------------------------------------
# Page: Stock Explorer
# ---------------------------------------------------------------------
elif page == "Stock Explorer":
    st.subheader("Stock explorer")
    ticker = st.selectbox("Choose a company", available, format_func=lambda x: company_labels[x])
    history = market[market["Ticker"] == ticker].sort_values("Date").copy()
    p = close[ticker].dropna()
    last = p.iloc[-1]
    first = p.iloc[0]
    ret = (last / first - 1) * 100
    a, b, c, d = st.columns(4)
    a.metric("Latest close", inr(last))
    b.metric("Period return", f"{ret:+.2f}%")
    bdelta = f"{ret:+.2f}%"
    c.metric("Period high", inr(p.max()))
    d.metric("Period low", inr(p.min()))
    tab1, tab2, tab3 = st.tabs(["Price & moving averages", "Returns distribution", "Data table"])
    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=p.index, y=p, name="Adjusted close", line=dict(width=2)))
        fig.add_trace(go.Scatter(x=ma20.index, y=ma20[ticker], name="20-day MA", line=dict(width=1.5)))
        fig.add_trace(go.Scatter(x=ma50.index, y=ma50[ticker], name="50-day MA", line=dict(width=1.5)))
        fig.update_layout(title=f"{NAMES.get(ticker, ticker)} — historical price", yaxis_title="Price (₹)")
        st.plotly_chart(style_chart(fig), use_container_width=True)
        if {"Open", "High", "Low", "Close"}.issubset(history.columns) and history["Open"].notna().any():
            candle = go.Figure(go.Candlestick(x=history["Date"], open=history["Open"], high=history["High"], low=history["Low"], close=history["Close"], name="OHLC"))
            candle.update_layout(title="Daily OHLC (adjusted)", xaxis_rangeslider_visible=False, yaxis_title="Price (₹)")
            st.plotly_chart(style_chart(candle, 380), use_container_width=True)
    with tab2:
        r = log_returns[ticker].dropna()
        fig = go.Figure()
        fig.add_trace(go.Histogram(x=r, nbinsx=55, histnorm="probability density", name="Log returns"))
        fig.update_layout(title="Daily log-return distribution", xaxis_title="Log return", yaxis_title="Density")
        st.plotly_chart(style_chart(fig, 360), use_container_width=True)
        st.write(f"Mean daily log return: **{r.mean():.5f}** · Standard deviation: **{r.std():.5f}** · Potential 3σ jump days: **{len(jumps[ticker])}**")
    with tab3:
        st.dataframe(history.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------
# Page: Risk and returns
# ---------------------------------------------------------------------
elif page == "Risk & Returns":
    st.subheader("Risk and return analysis")
    ann_return = log_returns.mean() * 252 * 100
    ann_vol = log_returns.std() * np.sqrt(252) * 100
    risk = pd.DataFrame({
        "Average daily log return (%)": log_returns.mean() * 100,
        "Annualised log return (%)": ann_return,
        "Daily volatility (%)": log_returns.std() * 100,
        "Annualised volatility (%)": ann_vol,
        "Potential jump days": pd.Series({t: len(jumps[t]) for t in available}),
    }).reindex(available)
    st.dataframe(risk.style.format("{:,.2f}"), use_container_width=True)
    left, right = st.columns(2)
    with left:
        fig = go.Figure(go.Bar(x=[NAMES.get(t, t) for t in available], y=ann_vol.reindex(available), name="Annual volatility"))
        fig.update_layout(title="Annualised volatility by company", yaxis_title="Volatility (%)")
        fig.update_xaxes(tickangle=-35)
        st.plotly_chart(style_chart(fig), use_container_width=True)
    with right:
        fig = go.Figure(go.Scatter(x=ann_vol.reindex(available), y=ann_return.reindex(available), mode="markers+text", text=[t.replace(".NS", "") for t in available], textposition="top center", marker=dict(size=11)))
        fig.update_layout(title="Risk vs return", xaxis_title="Annualised volatility (%)", yaxis_title="Annualised log return (%)")
        st.plotly_chart(style_chart(fig), use_container_width=True)
    ticker = st.selectbox("Rolling volatility company", available, format_func=lambda x: company_labels[x], key="risk_ticker")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=rolling20.index, y=rolling20[ticker] * 100, name="20-day rolling volatility"))
    fig.add_trace(go.Scatter(x=rolling50.index, y=rolling50[ticker] * 100, name="50-day rolling volatility"))
    fig.update_layout(title=f"{NAMES.get(ticker, ticker)} — rolling annualised volatility", yaxis_title="Volatility (%)")
    st.plotly_chart(style_chart(fig), use_container_width=True)
    st.markdown("### Potential unusual return days")
    jump_rows = []
    for t in available:
        for dt, value in jumps[t].items():
            jump_rows.append({"Ticker": t, "Company": NAMES.get(t, t), "Date": dt, "Log return": value, "Return (%)": (np.exp(value)-1)*100})
    if jump_rows:
        st.dataframe(pd.DataFrame(jump_rows).sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.write("No potential jump observations found in this sample.")


# ---------------------------------------------------------------------
# Page: Model parameters
# ---------------------------------------------------------------------
elif page == "Model Parameters":
    st.subheader("Stochastic model parameter estimates")
    st.caption("Parameters are estimated from the selected historical sample. OU estimates are shown only where the fitted autoregressive coefficient meets 0 < b < 1.")
    display_params = params.copy()
    display_params.insert(0, "Company", [NAMES.get(t, t) for t in display_params.index])
    display_params.insert(0, "Ticker", display_params.index)
    st.dataframe(display_params.reset_index(drop=True).style.format(precision=5), use_container_width=True, hide_index=True)
    ticker = st.selectbox("Inspect model inputs", available, format_func=lambda x: company_labels[x], key="param_ticker")
    p = params.loc[ticker]
    cards = st.columns(4)
    cards[0].metric("RW daily mean", f"{p['RW_Mean_Daily_Return']:.5f}")
    cards[1].metric("RW daily volatility", f"{p['RW_Daily_Volatility']:.5f}")
    cards[2].metric("GBM annual drift", f"{p['GBM_Annual_Drift']:.3f}")
    cards[3].metric("GBM annual volatility", f"{p['GBM_Annual_Volatility']:.3f}")
    st.markdown("**OU candidate variable**")
    ou_fig = go.Figure(go.Scatter(x=ou_variable.index, y=ou_variable[ticker], name="Log price deviation"))
    ou_fig.add_hline(y=0, line_dash="dash")
    ou_fig.update_layout(title="Log price minus 20-day log-price moving average", yaxis_title="Log-price deviation")
    st.plotly_chart(style_chart(ou_fig, 350), use_container_width=True)
    st.markdown("**Jump detection rule:** observations where the absolute deviation from the mean log return exceeds three standard deviations. These are statistical candidates, not verified market events.")


# ---------------------------------------------------------------------
# Page: Monte Carlo Lab
# ---------------------------------------------------------------------
elif page == "Monte Carlo Lab":
    st.subheader("Monte Carlo simulation lab")
    st.warning("These are model-based hypothetical price paths, not investment recommendations or reliable point forecasts. The OU model applies mean reversion to the notebook's log-price deviation variable.")
    c1, c2, c3 = st.columns(3)
    ticker = c1.selectbox("Company", available, format_func=lambda x: company_labels[x], key="mc_ticker")
    n_sims = c2.select_slider("Simulation paths", options=[250, 500, 1000, 2000, 5000], value=1000)
    horizon = c3.select_slider("Forecast horizon (trading days)", options=[21, 63, 126, 252], value=252)
    seed = st.number_input("Random seed", min_value=0, max_value=999999, value=42, step=1)
    if st.button("▶ Run simulations", type="primary", use_container_width=True):
        with st.spinner(f"Simulating {n_sims:,} paths across available models…"):
            sim = create_simulations(ticker, float(latest[ticker]), params, ou_variable, n_sims, horizon, int(seed))
        st.session_state["simulation_result"] = sim
        st.session_state["simulation_meta"] = {"ticker": ticker, "n_sims": n_sims, "horizon": horizon, "seed": seed}
    sim = st.session_state.get("simulation_result")
    meta = st.session_state.get("simulation_meta", {})
    if sim and meta.get("ticker") == ticker:
        chosen_model = st.selectbox("Model to visualise", list(sim.keys()))
        paths = sim[chosen_model]
        x = np.arange(paths.shape[1])
        fig = go.Figure()
        for i in range(min(80, paths.shape[0])):
            fig.add_trace(go.Scatter(x=x, y=paths[i], mode="lines", line=dict(width=0.7), opacity=0.13, showlegend=False, hoverinfo="skip"))
        median = np.percentile(paths, 50, axis=0)
        p05, p95 = np.percentile(paths, [5, 95], axis=0)
        fig.add_trace(go.Scatter(x=x, y=p95, line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x, y=p05, fill="tonexty", fillcolor="rgba(59,130,246,0.16)", line=dict(width=0), name="5th–95th percentile band"))
        fig.add_trace(go.Scatter(x=x, y=median, name="Median path", line=dict(width=3)))
        fig.add_hline(y=float(latest[ticker]), line_dash="dash", annotation_text="Latest close")
        fig.update_layout(title=f"{NAMES.get(ticker, ticker)} — {chosen_model}", xaxis_title="Future trading days", yaxis_title="Simulated price (₹)")
        st.plotly_chart(style_chart(fig, 470), use_container_width=True)
        rows = []
        for day in sorted(set([0, min(21, horizon), min(63, horizon), min(126, horizon), horizon])):
            vals = paths[:, day]
            rows.append({"Trading day": day, "5th percentile (₹)": np.percentile(vals, 5), "Median (₹)": np.percentile(vals, 50), "95th percentile (₹)": np.percentile(vals, 95)})
        st.markdown("### Scenario summary")
        st.dataframe(pd.DataFrame(rows).style.format({"5th percentile (₹)": "₹{:,.2f}", "Median (₹)": "₹{:,.2f}", "95th percentile (₹)": "₹{:,.2f}"}), use_container_width=True, hide_index=True)
        all_summaries = []
        for model_name, model_paths in sim.items():
            for day in sorted(set([0, min(21, horizon), min(63, horizon), min(126, horizon), horizon])):
                vals = model_paths[:, day]
                all_summaries.append({"Ticker": ticker, "Model": model_name, "Trading_Day": day, "P05": np.percentile(vals, 5), "Median": np.percentile(vals, 50), "P95": np.percentile(vals, 95)})
        st.download_button("⬇ Download simulation summary CSV", pd.DataFrame(all_summaries).to_csv(index=False).encode(), file_name=f"{ticker.replace('.','_')}_monte_carlo_summary.csv", mime="text/csv")
    else:
        st.info("Choose a company and click **Run simulations** to generate scenario paths.")


# ---------------------------------------------------------------------
# Page: Backtesting
# ---------------------------------------------------------------------
elif page == "Backtesting":
    st.subheader("Historical open/close backtesting")
    st.caption("Chronological 80/20 split. For each test day, the median of up to 504 prior valid overnight and intraday log returns is used to estimate the next open and close.")
    if "Open" not in market.columns or market["Open"].isna().all():
        st.warning("Opening-price data is unavailable. Backtesting requires a CSV containing Date, Ticker, Open and Close columns. The Yahoo Finance feed may omit Open for some uploaded datasets.")
    else:
        with st.spinner("Running chronological backtest…"):
            backtest_frames = []
            for ticker, group in market.groupby("Ticker"):
                result = backtest_one_ticker(group)
                if not result.empty:
                    result["Ticker"] = ticker
                    result["Company"] = NAMES.get(ticker, ticker)
                    backtest_frames.append(result)
            backtest = pd.concat(backtest_frames, ignore_index=True) if backtest_frames else pd.DataFrame()
        if backtest.empty:
            st.warning("There are not enough valid opening and closing observations to produce backtest results.")
        else:
            metric_df = metrics_table(backtest)
            m1, m2, m3 = st.columns(3)
            m1.metric("Test observations", f"{len(backtest):,}")
            m2.metric("Companies backtested", f"{backtest['Ticker'].nunique()}")
            m3.metric("Mean close MAPE", f"{metric_df['Close_MAPE_%'].mean():.2f}%")
            st.markdown("### Accuracy by company")
            st.dataframe(metric_df.style.format(precision=3), use_container_width=True, hide_index=True)
            ticker = st.selectbox("Company comparison", backtest["Ticker"].unique(), format_func=lambda x: company_labels.get(x, x), key="bt_ticker")
            plot = backtest[backtest["Ticker"] == ticker].sort_values("Date")
            fig = go.Figure()
            for col, label in [("Actual_Open", "Actual open"), ("Predicted_Open", "Predicted open"), ("Actual_Close", "Actual close"), ("Predicted_Close", "Predicted close")]:
                fig.add_trace(go.Scatter(x=plot["Date"], y=plot[col], mode="lines", name=label))
            fig.update_layout(title=f"{NAMES.get(ticker, ticker)} — actual vs predicted", yaxis_title="Price (₹)")
            st.plotly_chart(style_chart(fig, 430), use_container_width=True)
            st.markdown("### Detailed test predictions")
            st.dataframe(backtest.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
            st.download_button("⬇ Download backtest predictions", backtest.to_csv(index=False).encode(), file_name="Actual_vs_Predicted_Open_Close.csv", mime="text/csv")
            st.download_button("⬇ Download accuracy metrics", metric_df.to_csv(index=False).encode(), file_name="Stock_Prediction_Accuracy.csv", mime="text/csv")


# ---------------------------------------------------------------------
# Page: Downloads
# ---------------------------------------------------------------------
elif page == "Downloads":
    st.subheader("Export datasets and model outputs")
    summary = pd.DataFrame(index=available)
    summary.index.name = "Ticker"
    summary["Company"] = [NAMES.get(t, t) for t in available]
    summary["Average_Daily_Log_Return"] = log_returns.mean()
    summary["Daily_Volatility"] = log_returns.std()
    summary["Annualised_Volatility"] = log_returns.std() * np.sqrt(252)
    summary["Average_Stock_Price"] = close.mean()
    summary["Maximum_Stock_Price"] = close.max()
    summary["Minimum_Stock_Price"] = close.min()
    summary["Potential_Jump_Days"] = pd.Series({t: len(jumps[t]) for t in available})
    feature_frames = [
        close,
        daily_returns.add_suffix("_daily_return"),
        log_returns.add_suffix("_log_return"),
        rolling20.add_suffix("_volatility_20"),
        rolling50.add_suffix("_volatility_50"),
        ma20.add_suffix("_MA20"),
        ma50.add_suffix("_MA50"),
        ou_variable.add_suffix("_OU_variable"),
    ]
    features = pd.concat(feature_frames, axis=1)
    params_export = params.copy()
    st.markdown("Download the main tables generated by this application.")
    downloads = [
        ("Historical stock data", market, "Indian_10_Companies_Stock_Data.csv"),
        ("Engineered features", features.reset_index(), "Indian_10_Companies_Features.csv"),
        ("Statistical summary", summary.reset_index(), "Indian_10_Companies_Summary.csv"),
        ("Model parameters", params_export.reset_index(names="Ticker"), "Indian_10_Companies_Model_Parameters.csv"),
    ]
    for label, frame, filename in downloads:
        st.download_button(f"⬇ {label}", frame.to_csv(index=False).encode(), file_name=filename, mime="text/csv", use_container_width=True)
    st.divider()
    st.markdown("### Feature definitions")
    st.write("- **Daily return:** percentage change in closing price.")
    st.write("- **Log return:** natural logarithm of the ratio of consecutive closing prices.")
    st.write("- **Annualised volatility:** daily log-return standard deviation × √252.")
    st.write("- **Rolling volatility:** 20-day and 50-day rolling standard deviations, annualised.")
    st.write("- **Moving averages:** 20-day and 50-day simple moving averages.")
    st.write("- **OU candidate variable:** log price minus its 20-day rolling mean.")
    st.write("- **Potential jump day:** absolute deviation of a log return from its mean greater than three standard deviations.")

st.divider()
st.caption("NSE Stock Analytics • Educational research application • Data supplied by Yahoo Finance/yfinance • Not investment advice")
