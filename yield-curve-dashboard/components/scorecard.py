"""
Scorecard components — summary cards and yield tables rendered via Streamlit.
"""

import streamlit as st
import pandas as pd


def render_yield_scorecard(
    current_curve: pd.Series,
    curve_changes_df: pd.DataFrame,
) -> None:
    """Display a coloured table of current yields and recent changes per maturity."""
    if current_curve.empty or curve_changes_df.empty:
        st.info("Yield scorecard data is not available yet.")
        return

    # Build display DataFrame
    display = pd.DataFrame({"Current Yield (%)": current_curve})

    for col in ["1D", "1W", "1M"]:
        if col in curve_changes_df.columns:
            display[f"{col} Chg (%)"] = curve_changes_df[col]

    # Format numbers
    styled = display.style.format("{:.3f}")

    # Colour changes: green if yield fell (bonds rallied), red if rose
    def _color(val):
        if val < 0:
            return "color: #22C55E"
        elif val > 0:
            return "color: #EF4444"
        return "color: #FAFAFA"

    change_cols = [c for c in display.columns if "Chg" in c]
    styled = styled.map(_color, subset=change_cols)

    st.markdown("##### 📋 Yield Scorecard")
    st.dataframe(styled, height=420)


def render_market_summary_card(
    curve_shape: str,
    curve_color: str,
    current_spreads: dict,
    commodities_df: pd.DataFrame,
) -> None:
    """Render the top-level market summary banner and four metric cards."""
    # Shape banner
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, {curve_color}22, {curve_color}44);
            border-left: 5px solid {curve_color};
            border-radius: 8px;
            padding: 18px 28px;
            margin-bottom: 16px;
        ">
            <span style="font-size:14px; color:#AAA; letter-spacing:1px;">
                YIELD CURVE STATUS
            </span><br/>
            <span style="font-size:32px; font-weight:700; color:{curve_color};">
                {curve_shape}
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Metric Cards
    cols = st.columns(4)

    # 2s10s
    val_2s10s = current_spreads.get("2s10s", 0)
    cols[0].metric(
        "2s10s Spread",
        f"{val_2s10s:+.1f} bps",
        delta=f"{'Inverted' if val_2s10s < 0 else 'Normal'}",
        delta_color="inverse" if val_2s10s < 0 else "normal",
    )

    # 3M10Y
    val_3m10y = current_spreads.get("3M10Y", 0)
    cols[1].metric(
        "3M10Y Spread",
        f"{val_3m10y:+.1f} bps",
        delta=f"{'Inverted' if val_3m10y < 0 else 'Normal'}",
        delta_color="inverse" if val_3m10y < 0 else "normal",
    )

    # Gold
    if not commodities_df.empty and "GLD" in commodities_df.columns:
        gld = commodities_df["GLD"].dropna()
        if len(gld) >= 2:
            gld_price = gld.iloc[-1]
            gld_chg = ((gld.iloc[-1] / gld.iloc[-2]) - 1) * 100
            cols[2].metric("Gold (GLD)", f"${gld_price:.2f}", delta=f"{gld_chg:+.2f}%")
        else:
            cols[2].metric("Gold (GLD)", "N/A")
    else:
        cols[2].metric("Gold (GLD)", "N/A")

    # Crude Oil
    if not commodities_df.empty and "USO" in commodities_df.columns:
        uso = commodities_df["USO"].dropna()
        if len(uso) >= 2:
            uso_price = uso.iloc[-1]
            uso_chg = ((uso.iloc[-1] / uso.iloc[-2]) - 1) * 100
            cols[3].metric("Crude (USO)", f"${uso_price:.2f}", delta=f"{uso_chg:+.2f}%")
        else:
            cols[3].metric("Crude (USO)", "N/A")
    else:
        cols[3].metric("Crude (USO)", "N/A")
