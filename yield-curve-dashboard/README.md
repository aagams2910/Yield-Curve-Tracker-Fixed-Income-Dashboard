# 📈 Fixed Income & Yield Curve Analytics Dashboard

A professional-grade, real-time dashboard for tracking US Treasury yield curves, spreads, commodity reactions, and cross-asset correlations. Built with Streamlit, Plotly, and powered by FRED + Yahoo Finance data.

---

## Prerequisites

- **Python 3.9+**
- A free **FRED API key** (takes 30 seconds to get)

---

## 🚀 Quick Start

### 1. Clone / open the project folder

```bash
cd yield-curve-dashboard
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get your free FRED API key

1. Go to **https://fred.stlouisfed.org/docs/api/api_key.html**
2. Create a free account (or sign in)
3. Request an API key — it's instant

### 4. Add your key to the `.env` file

Open `.env` in the project root and replace the placeholder:

```
FRED_API_KEY=your_actual_key_here
```

### 5. Run the dashboard

```bash
streamlit run app.py
```

The app will open in your browser at **http://localhost:8501**.

---

## 📁 Project Structure

```
yield-curve-dashboard/
├── app.py                   # Main Streamlit application (5-tab layout)
├── data/
│   └── fetcher.py           # FRED & yFinance API data fetching
├── analysis/
│   └── metrics.py           # Spread calculations, curve classification, studies
├── components/
│   ├── yield_curve.py       # Yield curve charts (current, historical, heatmap)
│   ├── spread_tracker.py    # Spread history, comparison, gauge charts
│   ├── commodity_overlay.py # Yield vs commodity overlays, reaction bars, correlations
│   └── scorecard.py         # Summary metric cards and yield scorecard table
├── requirements.txt         # Python dependencies
├── .env                     # Your FRED API key (not committed to git)
├── .env.example             # Template for API keys
└── README.md                # This file
```

---

## 📊 Dashboard Tabs

| Tab | What It Shows |
|-----|---------------|
| **🏦 Yield Curve** | Current curve shape, historical overlay, yield heatmap, market summary |
| **📊 Spread Analysis** | Spread history with recession markers, inversion periods, scorecard |
| **🛢️ Commodity Reactions** | How Gold, Oil, Bonds react when the curve inverts |
| **🔗 Correlations** | 60-day rolling correlations between yields and major assets |
| **📖 Methodology** | Reference guide for interpreting all metrics and charts |

---

## 📡 Data Sources

| Source | Data | Frequency |
|--------|------|-----------|
| [FRED API](https://fred.stlouisfed.org/) | Treasury yields (1M–30Y), Federal Funds Rate | Daily |
| [Yahoo Finance](https://finance.yahoo.com/) | GLD, USO, UNG, TLT, HYG, DXY, VIX, S&P 500 | Real-time |

All data is cached for 1 hour to minimize API calls.

---

## 📸 Screenshots

*Run the app to see the live dashboard.*

---

## ⚠️ Disclaimer

This dashboard is for **informational and educational purposes only**. It does not constitute investment advice. Past yield curve behavior is not a guarantee of future outcomes.
