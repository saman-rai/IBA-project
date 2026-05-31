import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from database import initialize, get_connection
from kpi import (
    fetch_sales_df,
    calculate_all_kpis,
    product_performance,
    store_performance,
    weather_impact,
    category_breakdown,
    daily_sales_trend,
    payment_breakdown,
)
from weather_api import fetch_weather, get_weather_impact_insight

st.set_page_config(
    page_title="Starbucks | Smart Sales Analytics",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

STARBUCKS_GREEN = "#006241"
STARBUCKS_ACCENT = "#D4A843"
BG_DARK = "#1E1E1E"
CARD_BG = "#2D2D2D"


def inject_css():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}
    .main-header {{
        background: linear-gradient(135deg, {STARBUCKS_GREEN} 0%, #00704A 100%);
        padding: 28px 36px;
        border-radius: 18px;
        margin-bottom: 24px;
        color: white;
    }}
    .main-header h1 {{ font-size: 2.2rem; font-weight: 800; margin: 0; }}
    .main-header p {{ font-size: 1rem; opacity: 0.85; margin: 4px 0 0 0; }}
    .kpi-card {{
        background: {CARD_BG};
        border-radius: 14px;
        padding: 18px 22px;
        border-left: 5px solid {STARBUCKS_ACCENT};
        box-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }}
    .kpi-card h3 {{ color: #999; font-size: 0.78rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; margin: 0; }}
    .kpi-card .value {{ color: {STARBUCKS_ACCENT}; font-size: 2rem; font-weight: 800; margin: 4px 0; }}
    .kpi-card .sub {{ color: #777; font-size: 0.75rem; }}
    .metric-big {{ font-size: 1.8rem; font-weight: 800; color: {STARBUCKS_ACCENT}; }}
    .metric-label {{ font-size: 0.72rem; color: #888; text-transform: uppercase; letter-spacing: 0.4px; }}
    .weather-card {{
        background: linear-gradient(135deg, #1a3a4a 0%, #2a5a6a 100%);
        border-radius: 14px;
        padding: 18px 22px;
        color: white;
    }}
    .weather-card h4 {{ margin: 0 0 8px 0; font-size: 1rem; }}
    .weather-card .temp {{ font-size: 2.2rem; font-weight: 800; }}
    .insight-box {{
        background: {CARD_BG};
        border-left: 4px solid #4CAF50;
        border-radius: 8px;
        padding: 12px 18px;
        font-size: 0.9rem;
        color: #ccc;
    }}
    [data-testid="stSidebar"] {{ background-color: {BG_DARK}; }}
    [data-testid="stSidebar"] .stSelectbox label, [data-testid="stSidebar"] .stSlider label {{
        color: #ccc !important;
    }}
    </style>
    """, unsafe_allow_html=True)


def render_header():
    st.markdown("""
    <div class="main-header">
        <h1>☕ Starbucks Smart Sales Analytics</h1>
        <p>Automated KPI Dashboard &middot; Python &middot; SQLite &middot; Weather API &middot; Plotly</p>
    </div>
    """, unsafe_allow_html=True)


def render_kpi_cards(kpis):
    cols = st.columns(4)
    cards = [
        ("💵 Total Revenue", f"${kpis['total_revenue']:,.2f}", f"{kpis['total_orders']} orders"),
        ("📈 Avg Order Value", f"${kpis['avg_order_value']:.2f}", "per transaction"),
        ("🔄 Retention Rate", f"{kpis['customer_retention_rate']}%", f"{kpis['total_customers']} customers"),
        ("📊 Sales Growth", f"{'+' if kpis['sales_growth_rate'] >= 0 else ''}{kpis['sales_growth_rate']}%", "period-over-period"),
    ]
    for col, (label, value, sub) in zip(cols, cards):
        col.markdown(f"""
        <div class="kpi-card">
            <h3>{label}</h3>
            <div class="value">{value}</div>
            <div class="sub">{sub}</div>
        </div>
        """, unsafe_allow_html=True)


def render_secondary_kpis(kpis):
    c1, c2, c3, c4 = st.columns(4)
    items = [
        ("📦 Products", kpis["total_products"]),
        ("📍 Stores", kpis["total_stores"]),
        ("👥 Customers", kpis["total_customers"]),
        ("📋 Inventory Turnover", f"{kpis['inventory_turnover']:.1f}x"),
    ]
    for col, (label, val) in zip([c1, c2, c3, c4], items):
        col.markdown(f"""
        <div style="text-align:center; padding:12px;">
            <div class="metric-big">{val}</div>
            <div class="metric-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)


def render_weather_panel():
    with st.expander("🌤 Live Weather Intelligence (API Integration)", expanded=False):
        api_key = st.text_input("OpenWeatherMap API Key (optional — mock data used if empty)", type="password", key="weather_key")
        col1, col2, col3 = st.columns([2, 3, 3])
        city = col1.selectbox("City", ["Seoul", "Busan", "Incheon", "Daegu"])
        if col1.button("Fetch Weather"):
            weather = fetch_weather(city, api_key if api_key.strip() else None)
            emoji = {"sunny": "☀️", "hot": "🔥", "cloudy": "☁️", "rainy": "🌧"}.get(weather["condition"], "🌤")
            col2.markdown(f"""
            <div class="weather-card">
                <h4>{emoji} {weather['city']}</h4>
                <div class="temp">{weather['temperature']}°C</div>
                <div>Condition: <strong>{weather['condition'].title()}</strong> | Humidity: {weather['humidity']}%</div>
                <div style="font-size:0.7rem; opacity:0.7;">{weather.get('note', '')}</div>
            </div>
            """, unsafe_allow_html=True)
            insight = get_weather_impact_insight(weather)
            col3.markdown(f'<div class="insight-box">💡 <strong>Sales Insight:</strong><br>{insight}</div>', unsafe_allow_html=True)


def main():
    inject_css()
    render_header()

    initialize()
    df = fetch_sales_df()
    kpis = calculate_all_kpis()

    render_kpi_cards(kpis)
    st.markdown("<br>", unsafe_allow_html=True)
    render_secondary_kpis(kpis)

    st.markdown("---")

    with st.sidebar:
        st.markdown("## 🔍 Filters")
        locations = ["All"] + sorted(df["STORE_LOCATION"].unique().tolist())
        selected_location = st.selectbox("Store Location", locations)
        categories = ["All"] + sorted(df["CATEGORY"].unique().tolist())
        selected_category = st.selectbox("Product Category", categories)
        date_range = st.date_input(
            "Date Range",
            value=[df["DATE"].min(), df["DATE"].max()],
            min_value=df["DATE"].min().date(),
            max_value=df["DATE"].max().date(),
        )

        ws = ["All"] + sorted(df["WEATHER"].unique().tolist())
        selected_weather = st.selectbox("Weather Condition", ws)

        st.markdown("---")
        st.markdown("### 📄 About")
        st.markdown("""
        **Smart Sales Analytics & Automation System for Starbucks**
        
        University project demonstrating:
        - Python KPI automation
        - SQLite database management
        - Weather API integration
        - Power BI-style dashboards
        
        *Group 7 &mdash; Coding for Business*
        """)

    filtered = df.copy()
    if selected_location != "All":
        filtered = filtered[filtered["STORE_LOCATION"] == selected_location]
    if selected_category != "All":
        filtered = filtered[filtered["CATEGORY"] == selected_category]
    if selected_weather != "All":
        filtered = filtered[filtered["WEATHER"] == selected_weather]
    if len(date_range) == 2:
        d1, d2 = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        filtered = filtered[(filtered["DATE"] >= d1) & (filtered["DATE"] <= d2)]

    render_weather_panel()

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Sales Trends", "🏪 Store & Product", "👥 Customers", "📋 Raw Data"])

    with tab1:
        col_left, col_right = st.columns([3, 2])

        with col_left:
            st.subheader("Daily Sales Revenue Trend")
            trend = daily_sales_trend(filtered)
            fig = px.area(
                trend, x="DATE", y="REVENUE",
                title="",
                color_discrete_sequence=[STARBUCKS_GREEN],
            )
            fig.update_traces(line_shape="spline", fill="tozeroy", line=dict(width=3), fillcolor="rgba(0,98,65,0.2)")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                margin=dict(t=10),
                xaxis=dict(showgrid=False, title=None),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.08)", title="Revenue ($)"),
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_right:
            st.subheader("Revenue by Category")
            cat = category_breakdown(filtered)
            fig = px.pie(
                cat, values="TOTAL_REVENUE", names="CATEGORY",
                hole=0.5,
                color_discrete_sequence=["#006241", "#D4A843", "#8B4513", "#556B2F"],
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                margin=dict(t=10, b=10),
            )
            fig.update_traces(textinfo="percent+label", textfont_size=12)
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Payment Method Split")
            pay = payment_breakdown(filtered)
            fig = px.bar(
                pay, x="PAYMENT_METHOD", y="TOTAL_REVENUE",
                color="PAYMENT_METHOD",
                color_discrete_sequence=[STARBUCKS_GREEN, STARBUCKS_ACCENT],
                text="TOTAL_REVENUE",
            )
            fig.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                xaxis_title=None,
                yaxis_title="Revenue ($)",
                showlegend=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("Weather Impact on Sales")
            wi = weather_impact(filtered)
            fig = px.bar(
                wi, x="WEATHER", y="TOTAL_REVENUE",
                color="WEATHER",
                color_discrete_sequence=["#FFA726", "#E53935", "#78909C", "#42A5F5"],
                text="TOTAL_REVENUE",
            )
            fig.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                xaxis_title=None,
                yaxis_title="Revenue ($)",
                showlegend=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("🏪 Revenue by Store")
            stores = store_performance(filtered)
            fig = px.bar(
                stores, x="STORE_LOCATION", y="TOTAL_REVENUE",
                color="STORE_LOCATION",
                color_discrete_sequence=["#006241", "#00704A", "#1E8A5E", "#3DA575"],
                text="TOTAL_REVENUE",
            )
            fig.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                xaxis_title=None,
                yaxis_title="Revenue ($)",
                showlegend=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.subheader("📋 Orders per Store")
            stores2 = store_performance(filtered)
            fig = px.bar(
                stores2, x="STORE_LOCATION", y="TOTAL_ORDERS",
                color="STORE_LOCATION",
                color_discrete_sequence=["#D4A843", "#C49B3A", "#B58F32", "#A6832A"],
                text="TOTAL_ORDERS",
            )
            fig.update_traces(texttemplate="%{text}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                xaxis_title=None,
                yaxis_title="Orders",
                showlegend=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("☕ Product Performance")
        prod = product_performance(filtered)
        fig = px.bar(
            prod, x="TOTAL_REVENUE", y="PRODUCT_NAME",
            orientation="h",
            color="TOTAL_REVENUE",
            color_continuous_scale=["#00704A", "#006241", "#D4A843"],
            text="TOTAL_REVENUE",
        )
        fig.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#ccc",
            xaxis_title="Revenue ($)",
            yaxis_title=None,
            coloraxis_showscale=False,
            margin=dict(t=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("👥 Customer Purchase Frequency")
        cust_counts = filtered["CUSTOMER_ID"].value_counts().reset_index()
        cust_counts.columns = ["CUSTOMER_ID", "PURCHASE_COUNT"]
        fig = px.histogram(
            cust_counts, x="PURCHASE_COUNT", nbins=5,
            color_discrete_sequence=[STARBUCKS_GREEN],
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#ccc",
            xaxis_title="Number of Purchases",
            yaxis_title="Customer Count",
            margin=dict(t=10),
            bargap=0.1,
        )
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Top Customers by Spend")
            cust_spend = filtered.groupby("CUSTOMER_ID")["REVENUE"].sum().nlargest(10).reset_index()
            fig = px.bar(
                cust_spend, x="CUSTOMER_ID", y="REVENUE",
                color="REVENUE",
                color_continuous_scale=["#8B4513", "#D4A843"],
                text="REVENUE",
            )
            fig.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#ccc",
                xaxis_title=None,
                yaxis_title="Total Spend ($)",
                coloraxis_showscale=False,
                margin=dict(t=10),
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.markdown("<br>", unsafe_allow_html=True)
            st.metric("👥 Total Unique Customers", kpis["total_customers"])
            st.metric("🔄 Customer Retention Rate", f"{kpis['customer_retention_rate']}%")
            repeat = (filtered.groupby("CUSTOMER_ID")["ORDER_ID"].nunique() > 1).sum()
            st.metric("🔁 Repeat Customers", repeat)

    with tab4:
        st.subheader("Raw Sales Data")
        display_df = filtered.copy()
        display_df["DATE"] = display_df["DATE"].dt.strftime("%Y-%m-%d")
        display_df["REVENUE"] = display_df["REVENUE"].round(2)
        st.dataframe(
            display_df[[
                "ORDER_ID", "DATE", "STORE_LOCATION", "PRODUCT_NAME", "CATEGORY",
                "QUANTITY", "UNIT_PRICE", "REVENUE", "CUSTOMER_ID", "PAYMENT_METHOD", "WEATHER"
            ]],
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "📥 Download Filtered Data (CSV)",
            filtered.to_csv(index=False),
            "starbucks_sales_filtered.csv",
            "text/csv",
        )


if __name__ == "__main__":
    main()
