
import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import json
import os
import html
from datetime import date, timedelta

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Currency & Crypto Watchlist",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded"
)

CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

FRANKFURTER = "https://api.frankfurter.dev/v1"
COINGECKO = "https://api.coingecko.com/api/v3"


# =====================================================
# 2. VIOLET + MARINE GREEN THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(16,185,129,.18), transparent 30%),
        radial-gradient(circle at 90% 20%, rgba(168,85,247,.20), transparent 35%),
        linear-gradient(135deg, #022C22, #064E3B, #312E81, #581C87);
    color: #FFFFFF;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #022C22, #064E3B, #312E81, #581C87);
    border-right: 2px solid #A7F3D0;
}

h1 {
    color: #A7F3D0 !important;
    font-weight: 900 !important;
}

h2, h3 {
    color: #DDD6FE !important;
    font-weight: 800 !important;
}

.stApp p, .stApp label, .stMarkdown, .stCaption {
    color: #FFFFFF;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #A7F3D0 !important;
}

.hero-title {
    text-align: center;
    font-size: 38px;
    font-weight: 900;
    background: linear-gradient(90deg, #6EE7B7, #A78BFA, #E879F9, #6EE7B7);
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 5s linear infinite;
}

.hero-subtitle {
    text-align: center;
    color: #DDD6FE;
    font-size: 17px;
}

.section-heading {
    color: #A7F3D0;
    font-size: 25px;
    font-weight: 900;
    margin: 15px 0;
    animation: fadeIn .8s ease;
}

.metric-card {
    background: linear-gradient(135deg, #047857, #065F46, #4C1D95, #7E22CE);
    border: 1px solid #A7F3D0;
    border-radius: 20px;
    padding: 23px;
    min-height: 145px;
    box-shadow: 0 8px 25px rgba(0,0,0,.3);
    transition: all .4s ease;
    animation: floatCard 4s ease-in-out infinite;
    overflow-wrap: anywhere;
}

.metric-card:hover {
    transform: translateY(-9px) scale(1.025);
    box-shadow: 0 10px 30px rgba(52,211,153,.4);
    border-color: #DDD6FE;
}

.metric-title {
    color: #D1FAE5;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 12px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 900;
    margin-bottom: 12px;
}

.metric-change {
    color: #86EFAC;
    font-size: 13px;
    font-weight: 800;
}

.stButton > button {
    background: linear-gradient(90deg, #059669, #047857, #6D28D9, #9333EA);
    color: white !important;
    border: 1px solid #A7F3D0;
    border-radius: 12px;
    font-weight: 800;
    transition: all .3s ease;
}

.stButton > button:hover {
    transform: translateY(-3px) scale(1.03);
    box-shadow: 0 0 18px #34D399;
    border-color: #DDD6FE;
}

.stSelectbox label,
.stNumberInput label,
.stRadio label,
.stSlider label {
    color: #D1FAE5 !important;
    font-weight: bold;
}

[data-baseweb="select"] > div {
    background-color: #123D36;
    border-color: #A78BFA;
}

.stNumberInput input {
    background-color: #123D36;
    color: white;
}

hr {
    border-color: rgba(167,243,208,.45);
}

.footer {
    text-align: center;
    padding: 25px;
    margin-top: 35px;
    border-top: 1px solid #A78BFA;
    color: #D1FAE5;
}

@keyframes floatCard {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-6px); }
}

@keyframes gradientMove {
    0% { background-position: 0% center; }
    100% { background-position: 250% center; }
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. CACHE FUNCTIONS
# =====================================================

def save_cache(name, data):
    path = os.path.join(CACHE_DIR, name + ".json")
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)
    except (OSError, TypeError):
        pass


def load_cache(name):
    path = os.path.join(CACHE_DIR, name + ".json")
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, ValueError):
            return None
    return None


def api_get(url, cache_name, params=None):
    try:
        response = requests.get(
            url,
            params=params,
            timeout=15,
            headers={"User-Agent": "CurrencyCryptoWatchlist/1.0"}
        )
        response.raise_for_status()
        data = response.json()
        save_cache(cache_name, data)
        return data, False
    except (requests.RequestException, ValueError):
        cached = load_cache(cache_name)
        return cached, cached is not None


# =====================================================
# 4. CURRENCY DATA
# =====================================================

DEFAULT_CURRENCIES = {
    "USD": "US Dollar",
    "INR": "Indian Rupee",
    "EUR": "Euro",
    "GBP": "British Pound",
    "JPY": "Japanese Yen",
    "AUD": "Australian Dollar",
    "CAD": "Canadian Dollar",
    "CHF": "Swiss Franc",
    "CNY": "Chinese Yuan"
}


def get_currency_list():
    data, _ = api_get(
        f"{FRANKFURTER}/currencies",
        "currency_list"
    )
    if isinstance(data, dict) and data:
        return data
    return DEFAULT_CURRENCIES


def get_currency(base, target):
    today = date.today()
    start = today - timedelta(days=7)

    data, offline = api_get(
        f"{FRANKFURTER}/{start}..{today}",
        f"currency_{base}_{target}",
        {"from": base, "to": target}
    )

    if not data or not data.get("rates"):
        return None, None, offline

    records = [
        rates[target]
        for day, rates in sorted(data["rates"].items())
        if target in rates
    ]

    if not records:
        return None, None, offline

    current = records[-1]
    previous = records[-2] if len(records) > 1 else current

    return current, previous, offline


def get_currency_history(base, target, days):
    end = date.today()
    start = end - timedelta(days=days)

    data, offline = api_get(
        f"{FRANKFURTER}/{start}..{end}",
        f"history_{base}_{target}_{days}",
        {"from": base, "to": target}
    )

    if not data or not data.get("rates"):
        return None, offline

    records = []

    for day, rates in sorted(data["rates"].items()):
        if target in rates:
            records.append({
                "Date": pd.to_datetime(day),
                "Price": rates[target]
            })

    if not records:
        return None, offline

    return pd.DataFrame(records), offline


# =====================================================
# 5. CRYPTO DATA
# =====================================================

DEFAULT_COINS = {
    "Bitcoin": "bitcoin",
    "Ethereum": "ethereum",
    "Tether": "tether",
    "BNB": "binancecoin",
    "Solana": "solana",
    "XRP": "ripple",
    "Dogecoin": "dogecoin",
    "Cardano": "cardano",
    "TRON": "tron",
    "Litecoin": "litecoin"
}


def get_crypto(coin):
    data, offline = api_get(
        f"{COINGECKO}/simple/price",
        f"crypto_{coin}",
        {
            "ids": coin,
            "vs_currencies": "usd",
            "include_24hr_change": "true"
        }
    )

    if not data or coin not in data:
        return None, None, offline

    price = data[coin].get("usd")
    change = data[coin].get("usd_24h_change")

    return price, change, offline


def get_crypto_history(coin, days):
    data, offline = api_get(
        f"{COINGECKO}/coins/{coin}/market_chart",
        f"crypto_history_{coin}_{days}",
        {
            "vs_currency": "usd",
            "days": days
        }
    )

    if not data or not data.get("prices"):
        return None, offline

    df = pd.DataFrame(
        data["prices"],
        columns=["Timestamp", "Price"]
    )

    df["Date"] = pd.to_datetime(
        df["Timestamp"], unit="ms"
    )

    return df[["Date", "Price"]], offline


# =====================================================
# 6. PRICE CARD
# =====================================================

def metric_card(title, value, change, icon="💹"):
    title = html.escape(str(title))
    value = html.escape(str(value))
    change = html.escape(str(change))
    icon = html.escape(str(icon))

    card = (
        '<div class="metric-card">'
        f'<div class="metric-title">{icon} {title}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-change">{change}</div>'
        '</div>'
    )

    st.markdown(card, unsafe_allow_html=True)


# =====================================================
# 7. HEADER
# =====================================================

st.markdown(
    '<div class="hero-title">💹 CURRENCY & CRYPTO WATCHLIST</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">Your Smart Financial Tracking Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p style="text-align:center;color:#A7F3D0;">PYTHON HACKATHON · A.Y. 2026-27</p>',
    unsafe_allow_html=True
)

col1, col2 = st.columns([4, 1])

with col1:
    st.caption(f"📅 Dashboard Date: {date.today()}")

with col2:
    if st.button("🔄 Refresh Live Data"):
        st.rerun()


# =====================================================
# 8. SIDEBAR - CORRECTED HTML
# =====================================================

st.sidebar.markdown(
    '<div style="text-align:center;padding:15px;">'
    '<div style="font-size:45px;">⚙️</div>'
    '<h2 style="color:#A7F3D0;">Dashboard Settings</h2>'
    '<p>Financial Control Center</p>'
    '</div>',
    unsafe_allow_html=True
)

st.sidebar.markdown("### Choose Section")

section = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Currency Tracker",
        "Crypto Tracker",
        "Price History",
        "Price Alerts",
        "Currency Converter"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    '<div style="background:linear-gradient(135deg,#047857,#6D28D9);'
    'padding:15px;border-radius:12px;text-align:center;'
    'color:white;font-weight:bold;">'
    '🌐 Live data is provided by public APIs.'
    '</div>',
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

st.sidebar.markdown("### 💎 About Project")
st.sidebar.write("Currency & Crypto Watchlist")

st.sidebar.markdown("""
- 💱 Live currency rates
- 🪙 Cryptocurrency prices
- 📈 Price history
- 📊 Moving averages
- 🔔 Smart price alerts
- 🔄 Currency converter
- 📦 Offline cache
""")

st.sidebar.markdown("---")
st.sidebar.caption("PYTHON HACKATHON · A.Y. 2026-27")


# =====================================================
# 9. DASHBOARD
# =====================================================

if section == "Dashboard":

    st.markdown(
        '<div class="section-heading">🌟 Market Overview</div>',
        unsafe_allow_html=True
    )

    currencies = [("USD", "INR"), ("EUR", "INR"), ("GBP", "INR")]
    cols = st.columns(3)

    for col, (base, target) in zip(cols, currencies):
        with col:
            with st.spinner(f"Loading {base}/{target}..."):
                current, previous, offline = get_currency(base, target)

            if current is not None:
                change = ((current - previous) / previous * 100) if previous else 0

                metric_card(
                    f"{base}/{target}",
                    f"₹ {current:,.2f}",
                    f"{change:+.2f}% since previous available day",
                    "💱"
                )

                if offline:
                    st.caption("📦 Cached data")
            else:
                st.warning(f"{base}/{target} unavailable")

    st.markdown("---")

    st.markdown(
        '<div class="section-heading">🪙 Cryptocurrency Market</div>',
        unsafe_allow_html=True
    )

    featured = [
        ("Bitcoin", "bitcoin"),
        ("Ethereum", "ethereum"),
        ("Solana", "solana")
    ]

    cols = st.columns(3)

    for col, (name, coin) in zip(cols, featured):
        with col:
            with st.spinner(f"Loading {name}..."):
                price, change, offline = get_crypto(coin)

            if price is not None:
                change_text = (
                    f"{change:+.2f}% in 24 hours"
                    if change is not None else
                    "24-hour change unavailable"
                )

                metric_card(
                    name,
                    f"$ {price:,.2f}",
                    change_text,
                    "🪙"
                )

                if offline:
                    st.caption("📦 Cached data")
            else:
                st.warning(f"{name} data unavailable")

    st.markdown("---")

    st.markdown(
        '<div class="section-heading">✨ Financial Snapshot</div>',
        unsafe_allow_html=True
    )

    st.success("Your Currency & Crypto Watchlist is ready!")

    st.info(
        "Track exchange rates, cryptocurrency prices and market movements in one place."
    )


# =====================================================
# 10. CURRENCY TRACKER
# =====================================================

elif section == "Currency Tracker":

    st.markdown(
        '<div class="section-heading">💱 Currency Exchange Tracker</div>',
        unsafe_allow_html=True
    )

    currency_list = get_currency_list()
    currencies = sorted(currency_list.keys())

    col1, col2 = st.columns(2)

    with col1:
        base = st.selectbox(
            "From Currency",
            currencies,
            index=currencies.index("USD") if "USD" in currencies else 0
        )

    with col2:
        target = st.selectbox(
            "To Currency",
            currencies,
            index=currencies.index("INR") if "INR" in currencies else 0
        )

    if base == target:
        st.warning("Please select different currencies.")
    else:
        current, previous, offline = get_currency(base, target)

        if current is not None:
            change = ((current - previous) / previous * 100) if previous else 0

            metric_card(
                f"{base}/{target}",
                f"{current:,.4f}",
                f"{change:+.2f}% since previous available day",
                "💱"
            )

            st.success(f"1 {base} = {current:,.4f} {target}")

            if offline:
                st.warning("Showing cached exchange-rate data.")
        else:
            st.error("Currency information unavailable.")


# =====================================================
# 11. CRYPTO TRACKER
# =====================================================

elif section == "Crypto Tracker":

    st.markdown(
        '<div class="section-heading">₿ Cryptocurrency Explorer</div>',
        unsafe_allow_html=True
    )

    name = st.selectbox(
        "Choose Cryptocurrency",
        list(DEFAULT_COINS.keys())
    )

    coin = DEFAULT_COINS[name]
    price, change, offline = get_crypto(coin)

    if price is not None:
        change_text = (
            f"{change:+.2f}% in 24 hours"
            if change is not None else
            "24-hour change unavailable"
        )

        metric_card(
            name,
            f"$ {price:,.4f}",
            change_text,
            "🪙"
        )

        if offline:
            st.warning("Showing cached cryptocurrency data.")
    else:
        st.error("Unable to retrieve cryptocurrency data.")


# =====================================================
# 12. PRICE HISTORY + MOVING AVERAGE
# =====================================================

elif section == "Price History":

    st.markdown(
        '<div class="section-heading">📈 Price History & Analytics</div>',
        unsafe_allow_html=True
    )

    asset_type = st.radio(
        "Choose Asset Type",
        ["Currency", "Cryptocurrency"],
        horizontal=True
    )

    days = st.select_slider(
        "Select History Period",
        options=[7, 30, 90],
        value=30
    )

    df = None
    offline = False
    chart_title = ""
    y_title = "Price"

    if asset_type == "Currency":

        currency_list = get_currency_list()
        currencies = sorted(currency_list.keys())

        col1, col2 = st.columns(2)

        with col1:
            base = st.selectbox(
                "Base Currency",
                currencies,
                key="history_base"
            )

        with col2:
            target = st.selectbox(
                "Target Currency",
                currencies,
                index=currencies.index("INR") if "INR" in currencies else 0,
                key="history_target"
            )

        if base != target:
            df, offline = get_currency_history(base, target, days)
            chart_title = f"{base}/{target} Price History"
            y_title = f"Rate in {target}"
        else:
            st.warning("Choose different currencies.")

    else:

        name = st.selectbox(
            "Select Cryptocurrency",
            list(DEFAULT_COINS.keys())
        )

        coin = DEFAULT_COINS[name]

        df, offline = get_crypto_history(coin, days)
        chart_title = f"{name} Price History"
        y_title = "Price in USD"

    if df is not None and not df.empty:

        df = df.copy()

        df["Moving Average"] = df["Price"].rolling(
            window=7,
            min_periods=1
        ).mean()

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["Price"],
                name="Market Price",
                mode="lines",
                line=dict(color="#34D399", width=3),
                fill="tozeroy",
                fillcolor="rgba(52,211,153,0.10)"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=df["Date"],
                y=df["Moving Average"],
                name="7-Point Moving Average",
                mode="lines",
                line=dict(color="#C084FC", width=3, dash="dash")
            )
        )

        fig.update_layout(
            title=chart_title,
            template="plotly_dark",
            paper_bgcolor="#064E3B",
            plot_bgcolor="#123D36",
            font=dict(color="#FFFFFF", size=14),
            xaxis_title="Date",
            yaxis_title=y_title,
            hovermode="x unified",
            height=480,
            legend=dict(orientation="h", y=1.12)
        )

        st.plotly_chart(fig, use_container_width=True)

        if offline:
            st.warning("Showing cached historical data.")

        st.markdown("### 📋 Historical Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Historical information unavailable. Please try again.")


# =====================================================
# 13. PRICE ALERTS
# =====================================================

elif section == "Price Alerts":

    st.markdown(
        '<div class="section-heading">🔔 Smart Price Alerts</div>',
        unsafe_allow_html=True
    )

    st.write("Create custom currency price alerts.")

    currency_list = get_currency_list()
    currencies = sorted(currency_list.keys())

    col1, col2 = st.columns(2)

    with col1:
        base = st.selectbox(
            "Base Currency",
            currencies,
            index=currencies.index("USD") if "USD" in currencies else 0
        )

    with col2:
        target = st.selectbox(
            "Target Currency",
            currencies,
            index=currencies.index("INR") if "INR" in currencies else 0
        )

    threshold = st.number_input(
        "Alert when rate goes above",
        min_value=0.01,
        value=90.0,
        step=0.5
    )

    if st.button("➕ Create Price Alert"):

        if base == target:
            st.error("Select different currencies.")
        else:
            alerts = load_cache("alerts") or []

            alerts.append({
                "base": base,
                "target": target,
                "threshold": threshold
            })

            save_cache("alerts", alerts)

            st.success("Price alert created successfully!")
            st.rerun()

    st.markdown("---")
    st.markdown("### 📋 Active Alerts")

    alerts = load_cache("alerts") or []

    if not alerts:
        st.info("No alerts created yet.")

    for index, alert in enumerate(alerts):

        st.markdown(f"#### 🔹 {alert['base']} / {alert['target']}")

        st.write(f"Alert threshold: {alert['threshold']:.2f}")

        current, previous, offline = get_currency(
            alert["base"],
            alert["target"]
        )

        if current is not None:

            st.write(f"Current rate: {current:.4f}")

            if current > alert["threshold"]:
                st.error(
                    f"🚨 ALERT! Rate is above {alert['threshold']:.2f}"
                )
            else:
                st.success("Rate is below your alert threshold.")

            if offline:
                st.caption("Checked using cached data.")
        else:
            st.warning("Unable to check this alert.")

        if st.button("🗑️ Delete Alert", key=f"delete_{index}"):
            alerts.pop(index)
            save_cache("alerts", alerts)
            st.rerun()

        st.markdown("---")


# =====================================================
# 14. CURRENCY CONVERTER
# =====================================================

elif section == "Currency Converter":

    st.markdown(
        '<div class="section-heading">🔄 Currency Converter</div>',
        unsafe_allow_html=True
    )

    st.write("Convert money between different currencies.")

    amount = st.number_input(
        "Enter Amount",
        min_value=0.0,
        value=100.0,
        step=10.0
    )

    currency_list = get_currency_list()
    currencies = sorted(currency_list.keys())

    col1, col2 = st.columns(2)

    with col1:
        base = st.selectbox(
            "From Currency",
            currencies,
            index=currencies.index("USD") if "USD" in currencies else 0
        )

    with col2:
        target = st.selectbox(
            "To Currency",
            currencies,
            index=currencies.index("INR") if "INR" in currencies else 0
        )

    if st.button("💱 Convert Currency"):

        if base == target:

            metric_card(
                "Converted Amount",
                f"{amount:,.2f} {target}",
                "Same currency",
                "💱"
            )

        else:

            rate, previous, offline = get_currency(base, target)

            if rate is not None:

                result = amount * rate

                metric_card(
                    "Converted Amount",
                    f"{result:,.2f} {target}",
                    f"1 {base} = {rate:.4f} {target}",
                    "💱"
                )

                if offline:
                    st.warning("Using cached exchange rates.")

            else:
                st.error("Conversion unavailable. Please try again.")


# =====================================================
# 15. FOOTER
# =====================================================

st.markdown(
    '<div class="footer">'
    '<h3 style="color:#A7F3D0;">💹 Currency & Crypto Watchlist</h3>'
    '<p>PYTHON HACKATHON · A.Y. 2026-27</p>'
    '<p>Powered by Frankfurter API & CoinGecko API</p>'
    '<p>Built using Python | Streamlit | Pandas | Plotly</p>'
    '<p style="color:#C4B5FD;">'
    '✨ Track Smart. Explore Markets. Stay Updated. ✨'
    '</p>'
    '</div>',
    unsafe_allow_html=True
)
