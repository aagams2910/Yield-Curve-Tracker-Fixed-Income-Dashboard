"""
Spread tracker chart components — spread history, comparison, and gauge.
"""

import plotly.graph_objects as go
import pandas as pd

DARK_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="#0E1117",
    plot_bgcolor="#0E1117",
    font=dict(color="#FAFAFA"),
    xaxis=dict(gridcolor="#2A2A2A"),
    yaxis=dict(gridcolor="#2A2A2A"),
    height=480,
    margin=dict(l=60, r=30, t=60, b=50),
)

# Recession start dates for vertical markers
RECESSION_DATES = pd.to_datetime(["2001-03-01", "2008-12-01", "2020-02-01"]).tolist()


def plot_spread_history(
    spreads_df: pd.DataFrame,
    spread_name: str = "2s10s",
) -> go.Figure:
    """Line chart of a single spread over time, with inversion shading and recession markers."""
    if spreads_df.empty or spread_name not in spreads_df.columns:
        return go.Figure()

    series = spreads_df[spread_name]

    fig = go.Figure()

    # Main spread line
    fig.add_trace(go.Scatter(
        x=series.index,
        y=series.values,
        mode="lines",
        name=spread_name,
        line=dict(color="#00D4FF", width=2),
        hovertemplate="Date: %{x|%Y-%m-%d}<br>Spread: %{y:.1f} bps<extra></extra>",
    ))

    # Red-shaded inversion zone (fill to zero when negative)
    neg = series.copy()
    neg[neg >= 0] = 0
    fig.add_trace(go.Scatter(
        x=neg.index,
        y=neg.values,
        fill="tozeroy",
        fillcolor="rgba(255,0,0,0.18)",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip",
    ))

    # Zero reference line
    fig.add_hline(y=0, line_dash="dash", line_color="#FF4444", line_width=1.5,
                  annotation_text="Below 0 = Inverted Curve",
                  annotation_position="bottom right",
                  annotation_font=dict(color="#FF6B6B", size=11))

    # Recession vertical lines
    for date in RECESSION_DATES:
        fig.add_vline(x=date, line_dash="dot", line_color="#888888", line_width=1)
        fig.add_annotation(x=date, y=1, yref="paper", text="Recession",
                           showarrow=False, font=dict(color="#888888", size=9),
                           yanchor="bottom")

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text=f"{spread_name} Treasury Spread (bps)", font=dict(size=20)),
        xaxis_title="Date",
        yaxis_title="Spread (bps)",
        showlegend=False,
    )

    return fig


def plot_all_spreads_comparison(spreads_df: pd.DataFrame) -> go.Figure:
    """Overlay all four Treasury spreads on a single chart."""
    if spreads_df.empty:
        return go.Figure()

    colors = {
        "2s10s": "#00D4FF",
        "2s30s": "#FFD700",
        "5s30s": "#90EE90",
        "3M10Y": "#C084FC",
    }

    fig = go.Figure()
    for col, color in colors.items():
        if col in spreads_df.columns:
            fig.add_trace(go.Scatter(
                x=spreads_df.index,
                y=spreads_df[col],
                mode="lines",
                name=col,
                line=dict(color=color, width=2),
                hovertemplate=f"{col}: " + "%{y:.1f} bps<br>%{x|%Y-%m-%d}<extra></extra>",
            ))

    fig.add_hline(y=0, line_dash="dash", line_color="#FF4444", line_width=1)

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text="All Treasury Spreads Comparison", font=dict(size=20)),
        xaxis_title="Date",
        yaxis_title="Spread (bps)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )

    return fig


def plot_spread_gauge(current_2s10s_value: float) -> go.Figure:
    """Gauge chart showing the current 2s10s spread value."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=current_2s10s_value,
        number=dict(suffix=" bps", font=dict(size=36)),
        title=dict(text="Current 2s10s Spread", font=dict(size=18, color="#FAFAFA")),
        gauge=dict(
            axis=dict(range=[-200, 300], tickwidth=1, tickcolor="#FAFAFA"),
            bar=dict(color="#00D4FF"),
            bgcolor="#1A1A2E",
            borderwidth=2,
            bordercolor="#2A2A2A",
            steps=[
                dict(range=[-200, 0], color="rgba(255,0,0,0.25)"),
                dict(range=[0, 50], color="rgba(255,215,0,0.25)"),
                dict(range=[50, 300], color="rgba(0,170,0,0.25)"),
            ],
            threshold=dict(
                line=dict(color="#FF4444", width=4),
                thickness=0.75,
                value=0,
            ),
        ),
    ))

    fig.update_layout(
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="#FAFAFA"),
        height=350,
        margin=dict(l=30, r=30, t=60, b=30),
    )

    return fig
