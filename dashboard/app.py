"""
PayGuard — Streamlit Dashboard
Run: streamlit run dashboard/app.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
import plotly.express as px

from modules.failure_predictor import predict_failure_risk
from modules.reconciler import reconcile

st.set_page_config(page_title="PayGuard", page_icon="💳", layout="wide")
st.markdown("## 💳 PayGuard")
st.markdown("**Payment Failure Predictor & Auto-Reconciliation** | Inspired by Easebuzz's payment infrastructure")
st.divider()

tab1, tab2 = st.tabs(["🎯 Failure Risk Predictor", "🔄 Auto Reconciliation"])

with tab1:
    st.markdown("#### Predict failure risk before attempting a transaction")
    col1, col2 = st.columns(2)
    with col1:
        method = st.selectbox("Payment method", ["upi", "card", "netbanking", "wallet", "emi"])
        amount = st.number_input("Amount (₹)", min_value=1, value=5000)
        first_txn = st.checkbox("First-time customer")
        card_age = st.slider("Card age (days)", 1, 1000, 365)
    with col2:
        prev_fails = st.slider("Previous failed attempts", 0, 5, 0)
        network = st.selectbox("Network quality", ["good", "unknown", "weak"])
        hour = st.slider("Hour of day (24h)", 0, 23, 12)

    if st.button("🔍 Predict Risk", type="primary"):
        risk = predict_failure_risk(method, amount, first_txn, prev_fails, network, hour, card_age)
        color = {"low": "🟢", "medium": "🟡", "high": "🔴"}[risk.risk_level]
        st.markdown(f"### {color} Risk: {risk.risk_level.upper()} ({risk.risk_score}/100)")
        st.progress(int(risk.risk_score) / 100)
        st.markdown(f"**Suggested action:** {risk.suggested_action}")
        st.markdown("**Reasons:**")
        for r in risk.reasons:
            st.markdown(f"- {r}")

with tab2:
    st.markdown("#### Auto-match orders against bank settlements")

    sample_orders = [
        {"order_id": "ORD001", "txn_ref": "TXN1001", "amount": 1500.00, "status": "paid"},
        {"order_id": "ORD002", "txn_ref": "TXN1002", "amount": 2300.00, "status": "paid"},
        {"order_id": "ORD003", "txn_ref": "TXN1003", "amount": 999.00, "status": "paid"},
        {"order_id": "ORD004", "txn_ref": "TXN1004", "amount": 4500.00, "status": "paid"},
    ]
    sample_settlements = [
        {"txn_ref": "TXN1001", "amount": 1500.00, "settled_on": "2026-06-18"},
        {"txn_ref": "TXN1002", "amount": 2295.00, "settled_on": "2026-06-18"},
        {"txn_ref": "TXN1005", "amount": 750.00, "settled_on": "2026-06-19"},
    ]

    result = reconcile(sample_orders, sample_settlements)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Orders", result.summary["total_orders"])
    c2.metric("Matched", result.summary["matched_count"])
    c3.metric("Match Rate", f"{result.summary['match_rate_pct']}%")
    c4.metric("Unreconciled ₹", f"₹{result.summary['total_unreconciled_value']}")

    st.markdown("##### ❌ Unmatched Orders (no settlement found)")
    if result.unmatched_orders:
        st.dataframe(pd.DataFrame(result.unmatched_orders), use_container_width=True, hide_index=True)
    else:
        st.success("All orders matched!")

    st.markdown("##### ⚠️ Amount Mismatches")
    if result.amount_mismatches:
        st.dataframe(pd.DataFrame(result.amount_mismatches), use_container_width=True, hide_index=True)
    else:
        st.success("No mismatches!")

    st.markdown("##### 🔍 Unmatched Settlements (bank credit, no order found)")
    if result.unmatched_settlements:
        st.dataframe(pd.DataFrame(result.unmatched_settlements), use_container_width=True, hide_index=True)
    else:
        st.success("No orphan settlements!")

st.markdown("---")
st.markdown("<small>PayGuard — Open source project inspired by Easebuzz's payment reconciliation challenges. Not affiliated with Easebuzz. | Made in Pune 🇮🇳</small>", unsafe_allow_html=True)
