"""
Fixed Income & Yield Curve Analytics Dashboard — main Streamlit application.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# ── Page Configuration ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Yield Curve & Fixed Income Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Imports from project modules ──────────────────────────────────────────
from data.fetcher import DataFetcher
from analysis.metrics import YieldAnalytics
from components.yield_curve import (
    plot_current_yield_curve,
    plot_historical_curves,
    plot_yield_heatmap,
)
from components.spread_tracker import (
    plot_spread_history,
    plot_all_spreads_comparison,
    plot_spread_gauge,
)
from components.commodity_overlay import (
    plot_yield_vs_commodity,
    plot_inversion_commodity_reactions,
    plot_rolling_correlations,
)
from components.scorecard import render_yield_scorecard, render_market_summary_card

# ── Custom CSS for premium look ──────────────────────────────────────────
st.markdown("""
<style>

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1117 0%, #161B22 100%);
    }
    [data-testid="stSidebar"] .stMarkdown h1 { font-size: 1.4rem; }
    /* Metric card tweaks */
    [data-testid="stMetric"] {
        background: #161B2288;
        border: 1px solid #2A2A2A;
        border-radius: 10px;
        padding: 14px 18px;
    }
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background: #161B22;
        border-radius: 8px 8px 0 0;
    }
    /* Plotly chart remove logo */
    .modebar-btn[data-title="Produced with Plotly"] { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ── Initialise data fetcher ──────────────────────────────────────────────
fetcher = DataFetcher()

# ═════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("# 📈 Fixed Income Dashboard")
    st.caption("Real-time Yield Curve Analytics")
    st.divider()

    # ── Settings ──────────────────────────────────────────────────────
    st.markdown("### ⚙️ Settings")

    lookback_map = {"1 Year": 252, "2 Years": 504, "3 Years": 756, "5 Years": 1260}
    lookback_label = st.selectbox(
        "Date range", list(lookback_map.keys()), index=2, key="lookback"
    )
    lookback_days = lookback_map[lookback_label]

    commodity_options = ["GLD", "USO", "UNG", "TLT", "HYG"]
    selected_commodities = st.multiselect(
        "Commodities", commodity_options, default=["GLD", "USO", "TLT"], key="commodities"
    )

    spread_options = ["2s10s", "2s30s", "5s30s", "3M10Y"]
    selected_spread = st.selectbox("Primary spread", spread_options, index=0, key="spread")

    st.divider()

    # ── Data Status ───────────────────────────────────────────────────
    st.markdown("### 📡 Data Status")
    data_ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    st.markdown(f"🟢 Last updated: **{data_ts}**")

    st.divider()
    st.caption("Data: FRED API + Yahoo Finance")

# ═════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ═════════════════════════════════════════════════════════════════════════
with st.spinner("📡 Fetching Treasury yields from FRED..."):
    yields_df = fetcher.get_treasury_yields(fetcher.fred_api_key)

with st.spinner("📡 Loading commodity prices..."):
    commodities_df = fetcher.get_commodity_prices()

# Trim to lookback window
if not yields_df.empty:
    yields_trimmed = yields_df.iloc[-lookback_days:]
else:
    yields_trimmed = yields_df

if not commodities_df.empty:
    commodities_trimmed = commodities_df.iloc[-lookback_days:]
else:
    commodities_trimmed = commodities_df

# ── Pre-compute analytics ────────────────────────────────────────────────
analytics = YieldAnalytics()

current_curve = analytics.get_current_curve(yields_trimmed)
spreads_df = analytics.get_spreads(yields_trimmed)
curve_shape, curve_color = analytics.classify_curve_shape(spreads_df)
inversion_periods = analytics.detect_inversion_periods(spreads_df)
curve_changes = analytics.get_curve_change(yields_trimmed)
reaction_study = analytics.commodity_reaction_study(spreads_df, commodities_trimmed)
rolling_corr = analytics.calculate_rolling_correlations(yields_trimmed, commodities_trimmed)

# Current spread values dict
current_spreads = {}
if not spreads_df.empty:
    for col in spreads_df.columns:
        current_spreads[col] = spreads_df[col].iloc[-1]

# ═════════════════════════════════════════════════════════════════════════
# MAIN AREA — 5 TABS
# ═════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏦 Yield Curve",
    "📊 Spread Analysis",
    "🛢️ Commodity Reactions",
    "🔗 Correlations",
    "📖 Methodology",
])

# ─────────────────────────────────────────────────────────────────────────
# TAB 1 — Yield Curve
# ─────────────────────────────────────────────────────────────────────────
with tab1:
    # Row 1: Market summary
    render_market_summary_card(curve_shape, curve_color, current_spreads, commodities_df)

    # Row 2: Yield curve + gauge
    col_curve, col_gauge = st.columns([3, 2])
    with col_curve:
        if not current_curve.empty:
            fig = plot_current_yield_curve(current_curve, curve_shape, curve_color)
            st.plotly_chart(fig, config={"displaylogo": False}, key="current_yield_curve")
        else:
            st.warning("Yield curve data not available.")
    with col_gauge:
        val_2s10s = current_spreads.get("2s10s", 0)
        fig_gauge = plot_spread_gauge(val_2s10s)
        st.plotly_chart(fig_gauge, config={"displaylogo": False}, key="spread_gauge")

    # Row 3: Historical curves
    if not yields_trimmed.empty:
        fig_hist = plot_historical_curves(yields_trimmed)
        st.plotly_chart(fig_hist, config={"displaylogo": False}, key="historical_curves")

    # Row 4: Heatmap
    if not yields_trimmed.empty:
        fig_hm = plot_yield_heatmap(yields_trimmed)
        st.plotly_chart(fig_hm, config={"displaylogo": False}, key="yield_heatmap")

# ─────────────────────────────────────────────────────────────────────────
# TAB 2 — Spread Analysis
# ─────────────────────────────────────────────────────────────────────────
with tab2:
    # Row 1: Yield scorecard
    render_yield_scorecard(current_curve, curve_changes)

    # Row 2: Selected spread history
    if not spreads_df.empty:
        fig_sp = plot_spread_history(spreads_df, selected_spread)
        st.plotly_chart(fig_sp, config={"displaylogo": False}, key="spread_history")

    # Row 3: All spreads comparison
    if not spreads_df.empty:
        fig_all = plot_all_spreads_comparison(spreads_df)
        st.plotly_chart(fig_all, config={"displaylogo": False}, key="all_spreads")

    # Row 4: Two columns — inversion periods + current spread values
    col_inv, col_vals = st.columns(2)
    with col_inv:
        st.markdown("##### 📉 Inversion Periods (2s10s < 0)")
        if inversion_periods:
            inv_data = []
            for start, end, dur in inversion_periods:
                # Find max inversion depth in this period
                mask = (spreads_df.index >= start) & (spreads_df.index <= end)
                period_spreads = spreads_df.loc[mask, "2s10s"]
                max_inv = period_spreads.min() if not period_spreads.empty else 0
                inv_data.append({
                    "Start Date": start.strftime("%Y-%m-%d"),
                    "End Date": end.strftime("%Y-%m-%d"),
                    "Duration (days)": dur,
                    "Max Inversion (bps)": f"{max_inv:.1f}",
                })
            st.dataframe(pd.DataFrame(inv_data), hide_index=True)
        else:
            st.info("No inversion periods detected in selected range.")

    with col_vals:
        st.markdown("##### 📏 Current Spread Values")
        if current_spreads:
            spread_data = []
            for name, val in current_spreads.items():
                status = "🔴 Inverted" if val < 0 else ("🟡 Flat" if val < 25 else "🟢 Normal")
                spread_data.append({
                    "Spread": name,
                    "Current (bps)": f"{val:+.1f}",
                    "Status": status,
                })
            st.dataframe(pd.DataFrame(spread_data), hide_index=True)
        else:
            st.info("Spread data not available.")

# ─────────────────────────────────────────────────────────────────────────
# TAB 3 — Commodity Reactions
# ─────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown("""
    > **How do commodities historically react when the US yield curve inverts?**
    >
    > This tab studies the average returns of Gold, Crude Oil, and Long-Term Bonds
    > (TLT) in the 30, 60, and 90 days following each yield curve inversion event
    > detected in the dataset. Inversion is defined as the 2s10s spread falling
    > below zero.
    """)

    # Row 2: Reaction study
    if not reaction_study.empty:
        fig_react = plot_inversion_commodity_reactions(reaction_study)
        st.plotly_chart(fig_react, config={"displaylogo": False}, key="reaction_study")
    else:
        st.info("Not enough inversion events to generate the reaction study.")

    # Row 3: Yield vs each selected commodity
    for i, commodity in enumerate(selected_commodities):
        if commodity in commodities_trimmed.columns:
            fig_yc = plot_yield_vs_commodity(
                yields_trimmed, commodities_trimmed, commodity, inversion_periods
            )
            st.plotly_chart(fig_yc, config={"displaylogo": False}, key=f"yield_vs_{commodity}_{i}")

# ─────────────────────────────────────────────────────────────────────────
# TAB 4 — Correlations
# ─────────────────────────────────────────────────────────────────────────
with tab4:
    # Row 1: Rolling correlations
    if not rolling_corr.empty:
        fig_rc = plot_rolling_correlations(rolling_corr)
        st.plotly_chart(fig_rc, config={"displaylogo": False}, key="rolling_correlations")
    else:
        st.info("Correlation data not available.")

    # Row 2: Current correlation values
    st.markdown("##### Current Correlation Snapshot")
    c1, c2, c3 = st.columns(3)
    if not rolling_corr.empty:
        latest = rolling_corr.iloc[-1]
        if "10Y vs Gold" in latest.index:
            c1.metric("10Y vs Gold", f"{latest['10Y vs Gold']:.3f}")
        else:
            c1.metric("10Y vs Gold", "N/A")
        if "10Y vs Crude Oil" in latest.index:
            c2.metric("10Y vs Crude Oil", f"{latest['10Y vs Crude Oil']:.3f}")
        else:
            c2.metric("10Y vs Crude Oil", "N/A")
        if "2s10s vs VIX" in latest.index:
            c3.metric("2s10s vs VIX", f"{latest['2s10s vs VIX']:.3f}")
        else:
            c3.metric("2s10s vs VIX", "N/A")
    else:
        c1.metric("10Y vs Gold", "N/A")
        c2.metric("10Y vs Crude Oil", "N/A")
        c3.metric("2s10s vs VIX", "N/A")

# ─────────────────────────────────────────────────────────────────────────
# TAB 5 — Methodology
# ─────────────────────────────────────────────────────────────────────────
with tab5:
    st.markdown("""
    # 📖 Methodology & Reference Guide

    ---

    ## Yield Curve Spreads

    | Spread | Calculation | Significance |
    |--------|-------------|--------------|
    | **2s10s** | 10Y − 2Y | Most widely watched recession indicator. An inversion (negative value) has preceded every US recession since 1970. |
    | **3M10Y** | 10Y − 3M | The Federal Reserve's preferred recession probability indicator. Often inverts before the 2s10s. |
    | **2s30s** | 30Y − 2Y | Captures the full long-end vs short-end dynamic. Useful for steepening/flattening trades. |
    | **5s30s** | 30Y − 5Y | Reflects intermediate-to-long-end term premium. Less sensitive to Fed policy moves. |

    ---

    ## Reading the Yield Curve

    - **Normal / Steep**: Longer maturities yield more than shorter ones. The economy is
      expected to grow, and investors require extra compensation for holding longer-duration bonds.
    - **Flat**: Short and long rates converge. Usually signals uncertainty or a turning point in
      monetary policy.
    - **Inverted**: Short-term yields exceed long-term yields. Historically a reliable predictor
      of recessions within 6–24 months.

    ### Shape Classification (based on 2s10s spread)

    | Shape | 2s10s Range (bps) | Interpretation |
    |-------|-------------------|----------------|
    | 🔴 Deeply Inverted | < −50 | Strong recession signal; markets expect aggressive rate cuts |
    | 🟠 Inverted | −50 to 0 | Moderate recession risk; curve stress |
    | 🟡 Flat | 0 to 25 | Transition zone; monetary policy uncertainty |
    | 🟢 Normal | 25 to 100 | Healthy economic expectations |
    | 🟢 Steep | ≥ 100 | Strong growth expectations or early recovery |

    ---

    ## Commodity Reaction Study

    When the yield curve inverts, several asset classes tend to respond in characteristic ways:

    - **Gold (GLD)**: Often rallies as investors seek safe-haven assets. The stronger the
      inversion, the more pronounced the flight to gold tends to be.
    - **Long-Term Bonds (TLT)**: Typically appreciate as falling long-term yields drive up
      bond prices. This reflects expectations of future rate cuts.
    - **Crude Oil (USO)**: Reaction is mixed; recessions ultimately reduce demand, but
      supply-side factors can delay or offset the decline.

    The reaction study in Tab 3 shows **average returns** across all detected inversion events
    at 30, 60, and 90 days after the inversion began.

    ---

    ## Rolling Correlations

    60-day rolling correlations capture the evolving relationship between yields and asset prices:

    - **10Y vs Gold**: Typically negative — rising yields pressure non-yielding gold.
    - **10Y vs Crude Oil**: Can shift based on whether rate moves are driven by growth or inflation.
    - **10Y vs DXY**: Often positive — higher US yields attract capital, strengthening the dollar.
    - **2s10s vs VIX**: Usually negative — curve inversions coincide with rising volatility.

    ---

    ## Curve Change Analysis

    The scorecard shows yield changes over 1 day, 1 week, 1 month, and 1 quarter.
    Cells are color-coded:

    - 🟢 **Green** = Yield *fell* (bond prices rose — risk-off / flight to quality)
    - 🔴 **Red** = Yield *rose* (bond prices fell — risk-on / sell-off)

    ### Bull vs Bear Moves

    | Scenario | Short Rates | Long Rates | Meaning |
    |----------|------------|------------|---------|
    | Bull Steepening | ↓↓ | ↓ | Fed cutting; growth expectations recovering |
    | Bull Flattening | ↓ | ↓↓ | Flight to safety; long-end rallying hard |
    | Bear Steepening | ↑ | ↑↑ | Inflation fears; term premium rising |
    | Bear Flattening | ↑↑ | ↑ | Fed hiking; front-end selling off |

    ---

    ## Data Sources & Frequency

    | Source | Data | Update Frequency |
    |--------|------|-----------------|
    | **FRED API** | Treasury yields (DGS series), Federal Funds Rate | Daily (business days) |
    | **Yahoo Finance** | GLD, USO, UNG, TLT, HYG, DXY, VIX, S&P 500 | Real-time / 15-min delay |

    Data is cached for **1 hour** to reduce API load. Click the ⟳ refresh button in the
    sidebar or rerun the app to force a data update.

    ---

    *This dashboard is for informational and educational purposes only. It does not constitute
    investment advice. Past yield curve behavior is not a guarantee of future outcomes.*
    """)
