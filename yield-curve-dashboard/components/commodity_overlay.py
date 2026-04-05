"""
Commodity overlay chart components — yield vs commodity, reaction study, and correlations.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

DARK_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="#0E1117",
    plot_bgcolor="#0E1117",
    font=dict(color="#FAFAFA"),
    height=480,
    margin=dict(l=60, r=60, t=60, b=50),
)


def plot_yield_vs_commodity(
    yields_df: pd.DataFrame,
    commodities_df: pd.DataFrame,
    commodity: str = "GLD",
    inversion_periods: list = None,
) -> go.Figure:
    """Dual-axis chart: 10Y yield on left, commodity price (normalised to 100) on right."""
    if yields_df.empty or commodities_df.empty:
        return go.Figure()

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 10Y yield (left axis)
    if "10Y" in yields_df.columns:
        fig.add_trace(
            go.Scatter(
                x=yields_df.index,
                y=yields_df["10Y"],
                name="10Y Yield",
                line=dict(color="#00D4FF", width=2),
                hovertemplate="10Y: %{y:.3f}%<br>%{x|%Y-%m-%d}<extra></extra>",
            ),
            secondary_y=False,
        )

    # Commodity price normalised to 100 (right axis)
    if commodity in commodities_df.columns:
        prices = commodities_df[commodity].dropna()
        if len(prices) > 0:
            normed = (prices / prices.iloc[0]) * 100
            fig.add_trace(
                go.Scatter(
                    x=normed.index,
                    y=normed.values,
                    name=f"{commodity} (norm.)",
                    line=dict(color="#FFD700", width=2),
                    hovertemplate=f"{commodity}: " + "%{y:.1f}<br>%{x|%Y-%m-%d}<extra></extra>",
                ),
                secondary_y=True,
            )

    # Shade inversion periods
    if inversion_periods:
        for start, end, _ in inversion_periods:
            fig.add_vrect(
                x0=start, x1=end,
                fillcolor="rgba(255,0,0,0.1)",
                line_width=0,
            )

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text=f"10Y Yield vs {commodity} Price", font=dict(size=20)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis=dict(gridcolor="#2A2A2A"),
        yaxis=dict(gridcolor="#2A2A2A"),
    )
    fig.update_yaxes(title_text="Yield (%)", secondary_y=False)
    fig.update_yaxes(title_text=f"{commodity} (Normalised to 100)", secondary_y=True)

    return fig


def plot_inversion_commodity_reactions(reaction_df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart showing average commodity returns after curve inversion."""
    if reaction_df.empty:
        return go.Figure()

    fig = go.Figure()

    colors = {"30d": "#00D4FF", "60d": "#FFD700", "90d": "#C084FC"}

    for col in reaction_df.columns:
        vals = reaction_df[col]
        bar_colors = ["#22C55E" if v >= 0 else "#EF4444" for v in vals]
        fig.add_trace(go.Bar(
            x=reaction_df.index,
            y=vals,
            name=f"{col} Return",
            marker_color=colors.get(col, "#888888"),
            text=[f"{v:+.1f}%" for v in vals],
            textposition="outside",
            textfont=dict(size=12),
            hovertemplate="%{x}<br>Return: %{y:.2f}%<extra></extra>",
        ))

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(
            text="Average Commodity Returns After Yield Curve Inversion",
            font=dict(size=18),
        ),
        barmode="group",
        xaxis_title="Asset",
        yaxis_title="Average Return (%)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis=dict(gridcolor="#2A2A2A"),
        yaxis=dict(gridcolor="#2A2A2A"),
    )

    return fig


def plot_rolling_correlations(rolling_corr_df: pd.DataFrame) -> go.Figure:
    """Multi-line chart of 60-day rolling correlations between yields and assets."""
    if rolling_corr_df.empty:
        return go.Figure()

    colors = ["#00D4FF", "#FFD700", "#90EE90", "#C084FC"]
    fig = go.Figure()

    for col, color in zip(rolling_corr_df.columns, colors):
        fig.add_trace(go.Scatter(
            x=rolling_corr_df.index,
            y=rolling_corr_df[col],
            mode="lines",
            name=col,
            line=dict(color=color, width=2),
            hovertemplate=f"{col}: " + "%{y:.3f}<br>%{x|%Y-%m-%d}<extra></extra>",
        ))

    fig.add_hline(y=0, line_dash="dash", line_color="#555555", line_width=1)

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text="60-Day Rolling Correlations: Yields vs Assets", font=dict(size=20)),
        xaxis_title="Date",
        yaxis_title="Correlation",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        xaxis=dict(gridcolor="#2A2A2A"),
        yaxis=dict(gridcolor="#2A2A2A", range=[-1, 1]),
    )

    return fig
