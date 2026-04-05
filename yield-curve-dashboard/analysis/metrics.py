"""
Yield analytics module — all spread calculations, curve classification, and studies.
"""

import pandas as pd
import numpy as np
from datetime import timedelta


class YieldAnalytics:
    """Computes spreads, curve shape, inversion detection, and commodity reaction studies."""

    MATURITY_ORDER = ["1M", "3M", "6M", "1Y", "2Y", "5Y", "7Y", "10Y", "20Y", "30Y"]

    # ── Current Curve ─────────────────────────────────────────────────
    @staticmethod
    def get_current_curve(yields_df: pd.DataFrame) -> pd.Series:
        """Return the most recent complete yield curve as an ordered Series."""
        if yields_df.empty:
            return pd.Series(dtype=float)
        order = [m for m in YieldAnalytics.MATURITY_ORDER if m in yields_df.columns]
        latest = yields_df.iloc[-1][order]
        return latest

    # ── Spread Calculations ───────────────────────────────────────────
    @staticmethod
    def get_spreads(yields_df: pd.DataFrame) -> pd.DataFrame:
        """Calculate key Treasury spreads in basis points."""
        if yields_df.empty:
            return pd.DataFrame()
        spreads = pd.DataFrame(index=yields_df.index)
        if "10Y" in yields_df.columns and "2Y" in yields_df.columns:
            spreads["2s10s"] = (yields_df["10Y"] - yields_df["2Y"]) * 100
        if "30Y" in yields_df.columns and "2Y" in yields_df.columns:
            spreads["2s30s"] = (yields_df["30Y"] - yields_df["2Y"]) * 100
        if "30Y" in yields_df.columns and "5Y" in yields_df.columns:
            spreads["5s30s"] = (yields_df["30Y"] - yields_df["5Y"]) * 100
        if "10Y" in yields_df.columns and "3M" in yields_df.columns:
            spreads["3M10Y"] = (yields_df["10Y"] - yields_df["3M"]) * 100
        return spreads

    # ── Curve Shape Classification ────────────────────────────────────
    @staticmethod
    def classify_curve_shape(spreads_df: pd.DataFrame) -> tuple:
        """Classify the yield curve shape based on the current 2s10s spread."""
        if spreads_df.empty or "2s10s" not in spreads_df.columns:
            return "Unknown", "#888888"

        current = spreads_df["2s10s"].iloc[-1]

        if current < -50:
            return "Deeply Inverted", "#FF0000"
        elif current < 0:
            return "Inverted", "#FF6B6B"
        elif current < 25:
            return "Flat", "#FFD700"
        elif current < 100:
            return "Normal", "#90EE90"
        else:
            return "Steep", "#00AA00"

    # ── Inversion Period Detection ────────────────────────────────────
    @staticmethod
    def detect_inversion_periods(spreads_df: pd.DataFrame) -> list:
        """Find all historical periods where the 2s10s spread was negative."""
        if spreads_df.empty or "2s10s" not in spreads_df.columns:
            return []

        inverted = spreads_df["2s10s"] < 0
        periods = []
        in_inversion = False
        start_date = None

        for date, is_inv in inverted.items():
            if is_inv and not in_inversion:
                start_date = date
                in_inversion = True
            elif not is_inv and in_inversion:
                end_date = date
                duration = (end_date - start_date).days
                periods.append((start_date, end_date, duration))
                in_inversion = False

        # Handle ongoing inversion
        if in_inversion and start_date is not None:
            end_date = spreads_df.index[-1]
            duration = (end_date - start_date).days
            periods.append((start_date, end_date, duration))

        return periods

    # ── Commodity Reaction Study ──────────────────────────────────────
    @staticmethod
    def commodity_reaction_study(
        spreads_df: pd.DataFrame, commodities_df: pd.DataFrame
    ) -> pd.DataFrame:
        """Measure average commodity returns 30/60/90 days after curve inversion starts."""
        periods = YieldAnalytics.detect_inversion_periods(spreads_df)
        if not periods or commodities_df.empty:
            return pd.DataFrame()

        assets = {"Gold (GLD)": "GLD", "Crude Oil (USO)": "USO", "Bonds (TLT)": "TLT"}
        windows = [30, 60, 90]
        results = {f"{w}d": {} for w in windows}

        for label, ticker in assets.items():
            if ticker not in commodities_df.columns:
                continue
            for w in windows:
                returns = []
                for start, _, _ in periods:
                    start_idx = commodities_df.index.searchsorted(start)
                    end_idx = start_idx + w
                    if end_idx >= len(commodities_df):
                        continue
                    p0 = commodities_df[ticker].iloc[start_idx]
                    p1 = commodities_df[ticker].iloc[end_idx]
                    if p0 and p0 != 0:
                        returns.append(((p1 - p0) / p0) * 100)
                results[f"{w}d"][label] = np.mean(returns) if returns else 0.0

        return pd.DataFrame(results)

    # ── Rolling Correlations ──────────────────────────────────────────
    @staticmethod
    def calculate_rolling_correlations(
        yields_df: pd.DataFrame,
        commodities_df: pd.DataFrame,
        window: int = 60,
    ) -> pd.DataFrame:
        """Calculate 60-day rolling correlations between yields/spreads and assets."""
        if yields_df.empty or commodities_df.empty:
            return pd.DataFrame()

        # Align on common dates
        combined = yields_df[["10Y"]].join(commodities_df, how="inner")
        spreads = YieldAnalytics.get_spreads(yields_df)
        if "2s10s" in spreads.columns:
            combined["2s10s"] = spreads["2s10s"]

        corr_df = pd.DataFrame(index=combined.index)

        pairs = [
            ("10Y", "GLD", "10Y vs Gold"),
            ("10Y", "USO", "10Y vs Crude Oil"),
            ("10Y", "DXY", "10Y vs DXY"),
            ("2s10s", "^VIX", "2s10s vs VIX"),
        ]

        for col_a, col_b, name in pairs:
            if col_a in combined.columns and col_b in combined.columns:
                corr_df[name] = (
                    combined[col_a]
                    .rolling(window)
                    .corr(combined[col_b])
                )

        return corr_df.dropna(how="all")

    # ── Curve Change Analysis ─────────────────────────────────────────
    @staticmethod
    def get_curve_change(
        yields_df: pd.DataFrame,
        periods: list = None,
    ) -> pd.DataFrame:
        """Calculate yield changes for each maturity over 1d/1w/1m/1q periods."""
        if periods is None:
            periods = [1, 5, 21, 63]
        if yields_df.empty:
            return pd.DataFrame()

        order = [m for m in YieldAnalytics.MATURITY_ORDER if m in yields_df.columns]
        changes = {}
        labels = {1: "1D", 5: "1W", 21: "1M", 63: "1Q"}

        for p in periods:
            label = labels.get(p, f"{p}D")
            if len(yields_df) > p:
                diff = yields_df[order].iloc[-1] - yields_df[order].iloc[-(p + 1)]
                changes[label] = diff
            else:
                changes[label] = pd.Series(0.0, index=order)

        return pd.DataFrame(changes)
