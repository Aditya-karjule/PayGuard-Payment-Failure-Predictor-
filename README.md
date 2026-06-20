# 💳 PayGuard — Payment Failure Predictor & Auto-Reconciliation

> Open source project inspired by Easebuzz's payment infrastructure challenges.

## Problem

- 40% of customers abandon checkout after a payment failure
- Manual reconciliation between bank settlements and orders is slow and error-prone
- No way to know a transaction is likely to fail BEFORE attempting it

## Features

| Feature | What it does |
|---|---|
| 🎯 Failure Predictor | Scores transaction risk (0-100) before payment, suggests fallback action |
| 🔄 Auto Reconciliation | Matches orders against bank settlements, flags mismatches & missing entries |

## Quick Start

```bash
pip install streamlit plotly pandas
streamlit run dashboard/app.py
```

No API key needed — 100% rule-based, works offline.

## Tech Stack
Python · Streamlit · Plotly · Pandas

## Inspiration
Built around the exact pain points Easebuzz solves — failed transactions and reconciliation gaps for Indian merchants.

## Author
Built by aditya karjule— Pune, India 🇮🇳
