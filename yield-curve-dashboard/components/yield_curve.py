"""
Yield curve chart components — current curve, historical overlay, and heatmap.
"""

import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Shared dark theme layout settings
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


def plot_current_yield_curve(
    current_curve: pd.Series,
    curve_shape: str,
    curve_color: str,
) -> go.Figure:
    """Plot the latest US Treasury yield curve with maturity labels."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=current_curve.index.tolist(),
        y=current_curve.values,
        mode="lines+markers",
        line=dict(color=curve_color, width=3),
        marker=dict(size=10, color=curve_color, line=dict(width=2, color="#FFFFFF")),
        name="Current Curve",
        hovertemplate="<b>%{x}</b><br>Yield: %{y:.3f}%<extra></extra>",
    ))

    # Zero reference line
    fig.add_hline(y=0, line_dash="dash", line_color="#555555", line_width=1)

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(
            text=f"US Treasury Yield Curve — <span style='color:{curve_color}'>{curve_shape}</span>",
            font=dict(size=20),
        ),
        xaxis_title="Maturity",
        yaxis_title="Yield (%)",
        showlegend=False,
    )

    fig.update_xaxes(
        categoryorder="array",
        categoryarray=["1M", "3M", "6M", "1Y", "2Y", "5Y", "7Y", "10Y", "20Y", "30Y"],
    )

    return fig


def plot_historical_curves(yields_df: pd.DataFrame) -> go.Figure:
    """Overlay yield curves from today, 1M, 3M, 6M, and 1Y ago."""
    if yields_df.empty:
        return go.Figure()

    maturity_order = ["1M", "3M", "6M", "1Y", "2Y", "5Y", "7Y", "10Y", "20Y", "30Y"]
    cols = [m for m in maturity_order if m in yields_df.columns]

    offsets = {
        "Today": 0,
        "1 Month Ago": 21,
        "3 Months Ago": 63,
        "6 Months Ago": 126,
        "1 Year Ago": 252,
    }

    colors = ["#00D4FF", "#FF6B6B", "#FFD700", "#90EE90", "#C084FC"]
    fig = go.Figure()

    for (label, offset), color in zip(offsets.items(), colors):
        idx = len(yields_df) - 1 - offset
        if idx < 0:
            continue
        row = yields_df.iloc[idx][cols]
        date_str = yields_df.index[idx].strftime("%Y-%m-%d")
        fig.add_trace(go.Scatter(
            x=cols,
            y=row.values,
            mode="lines+markers",
            name=f"{label} ({date_str})",
            line=dict(color=color, width=2),
            marker=dict(size=6),
            hovertemplate="<b>%{x}</b><br>Yield: %{y:.3f}%<extra></extra>",
        ))

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text="Historical Yield Curve Comparison", font=dict(size=20)),
        xaxis_title="Maturity",
        yaxis_title="Yield (%)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    fig.update_xaxes(
        categoryorder="array",
        categoryarray=maturity_order,
    )

    return fig


def plot_yield_heatmap(yields_df: pd.DataFrame) -> go.Figure:
    """Heatmap of yield levels: x=maturity, y=month, color=yield."""
    if yields_df.empty:
        return go.Figure()

    maturity_order = ["1M", "3M", "6M", "1Y", "2Y", "5Y", "7Y", "10Y", "20Y", "30Y"]
    cols = [m for m in maturity_order if m in yields_df.columns]

    # Last 2 years, resample monthly (last observation)
    if len(yields_df) > 0:
        cutoff = yields_df.index[-1] - pd.Timedelta(days=730)
        two_years = yields_df[cols].loc[cutoff:].resample("ME").last().dropna()
    else:
        two_years = pd.DataFrame()

    fig = go.Figure(go.Heatmap(
        z=two_years.values,
        x=cols,
        y=[d.strftime("%Y-%m") for d in two_years.index],
        colorscale="RdYlGn_r",
        hovertemplate="Maturity: %{x}<br>Month: %{y}<br>Yield: %{z:.3f}%<extra></extra>",
        colorbar=dict(title="Yield %"),
    ))

    fig.update_layout(
        **DARK_LAYOUT,
        title=dict(text="Yield Level Heatmap (2Y)", font=dict(size=20)),
        xaxis_title="Maturity",
        yaxis_title="Date",
    )
    fig.update_xaxes(
        categoryorder="array",
        categoryarray=maturity_order,
    )

    return fig
