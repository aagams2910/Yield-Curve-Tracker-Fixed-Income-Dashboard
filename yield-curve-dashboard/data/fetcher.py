"""
Data fetching module — handles all API calls to FRED and Yahoo Finance.
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import yfinance as yf
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


class DataFetcher:
    """Centralized data fetcher for Treasury yields, commodities, and Fed data."""

    # FRED series IDs for US Treasury yields
    TREASURY_SERIES = {
        "DGS1MO": "1M",
        "DGS3MO": "3M",
        "DGS6MO": "6M",
        "DGS1": "1Y",
        "DGS2": "2Y",
        "DGS5": "5Y",
        "DGS7": "7Y",
        "DGS10": "10Y",
        "DGS20": "20Y",
        "DGS30": "30Y",
    }

    # Yahoo Finance tickers for commodities and market indices
    COMMODITY_TICKERS = {
        "GLD": "Gold ETF",
        "USO": "Crude Oil ETF",
        "UNG": "Natural Gas ETF",
        "TLT": "20+ Year Treasury Bond ETF",
        "HYG": "High Yield Corporate Bond ETF",
        "DX-Y.NYB": "US Dollar Index",
        "^VIX": "Volatility Index",
        "^GSPC": "S&P 500",
    }

    def __init__(self):
        """Initialize the data fetcher and validate the FRED API key."""
        self.fred_api_key = os.getenv("FRED_API_KEY", "")
        self.has_fred_key = (
            self.fred_api_key != ""
            and self.fred_api_key != "your_fred_api_key_here"
        )

    def _get_fred(self):
        """Return a configured Fred client or None if key is missing."""
        if not self.has_fred_key:
            return None
        from fredapi import Fred
        return Fred(api_key=self.fred_api_key)

    # ── Treasury Yields ───────────────────────────────────────────────
    @staticmethod
    @st.cache_data(ttl=3600, show_spinner=False)
    def get_treasury_yields(_api_key: str) -> pd.DataFrame:
        """Fetch 5 years of daily yield data for all Treasury maturities from FRED."""
        if not _api_key or _api_key == "your_fred_api_key_here":
            st.error(
                "🔑 **FRED API key not found.** Get your free key at "
                "[fred.stlouisfed.org](https://fred.stlouisfed.org/docs/api/api_key.html) "
                "and add it to your `.env` file."
            )
            return pd.DataFrame()

        try:
            from fredapi import Fred
            fred = Fred(api_key=_api_key)
            end = datetime.today()
            start = end - timedelta(days=5 * 365)

            frames = {}
            series_map = {
                "DGS1MO": "1M", "DGS3MO": "3M", "DGS6MO": "6M",
                "DGS1": "1Y", "DGS2": "2Y", "DGS5": "5Y",
                "DGS7": "7Y", "DGS10": "10Y", "DGS20": "20Y",
                "DGS30": "30Y",
            }

            for series_id, label in series_map.items():
                data = fred.get_series(
                    series_id,
                    observation_start=start,
                    observation_end=end,
                )
                frames[label] = data

            df = pd.DataFrame(frames)
            df.index = pd.to_datetime(df.index)
            df.index.name = "Date"
            # Forward-fill gaps then drop remaining NaNs
            df = df.ffill().dropna()
            return df

        except Exception as e:
            st.error(f"❌ Error fetching Treasury yields: {e}")
            return pd.DataFrame()

    # ── Commodity / Market Prices ─────────────────────────────────────
    @staticmethod
    @st.cache_data(ttl=3600, show_spinner=False)
    def get_commodity_prices() -> pd.DataFrame:
        """Fetch 5 years of daily prices for commodities & market indices via yFinance."""
        tickers = ["GLD", "USO", "UNG", "TLT", "HYG", "DX-Y.NYB", "^VIX", "^GSPC"]
        end = datetime.today()
        start = end - timedelta(days=5 * 365)

        try:
            raw = yf.download(
                tickers,
                start=start.strftime("%Y-%m-%d"),
                end=end.strftime("%Y-%m-%d"),
                auto_adjust=True,
                progress=False,
            )

            # yfinance returns multi-level columns when multiple tickers
            if isinstance(raw.columns, pd.MultiIndex):
                df = raw["Close"] if "Close" in raw.columns.get_level_values(0) else raw.iloc[:, :len(tickers)]
            else:
                df = raw

            # Rename DX-Y.NYB → DXY for convenience
            if "DX-Y.NYB" in df.columns:
                df = df.rename(columns={"DX-Y.NYB": "DXY"})

            df.index = pd.to_datetime(df.index)
            df.index.name = "Date"
            df = df.ffill().dropna(how="all")
            return df

        except Exception as e:
            st.warning(f"⚠️ Error fetching commodity prices: {e}")
            return pd.DataFrame()

    # ── Federal Funds Rate ────────────────────────────────────────────
    @staticmethod
    @st.cache_data(ttl=3600, show_spinner=False)
    def get_fed_decisions(_api_key: str) -> pd.DataFrame:
        """Fetch the Federal Funds Rate (FEDFUNDS) series from FRED."""
        if not _api_key or _api_key == "your_fred_api_key_here":
            return pd.DataFrame()

        try:
            from fredapi import Fred
            fred = Fred(api_key=_api_key)
            end = datetime.today()
            start = end - timedelta(days=5 * 365)
            data = fred.get_series(
                "FEDFUNDS",
                observation_start=start,
                observation_end=end,
            )
            df = pd.DataFrame({"FedFundsRate": data})
            df.index = pd.to_datetime(df.index)
            df.index.name = "Date"
            return df.dropna()

        except Exception as e:
            st.warning(f"⚠️ Error fetching Fed Funds Rate: {e}")
            return pd.DataFrame()
