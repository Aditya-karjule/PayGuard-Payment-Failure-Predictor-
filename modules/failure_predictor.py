"""
PayGuard — Payment Failure Predictor
Predicts likelihood of a transaction failing BEFORE it's attempted,
based on known risk signals (no API needed, pure rule-based scoring).
"""

from dataclasses import dataclass


@dataclass
class FailureRisk:
    risk_score: float        # 0-100, higher = more likely to fail
    risk_level: str          # low / medium / high
    reasons: list
    suggested_action: str


def predict_failure_risk(
    payment_method: str,
    amount: float,
    is_first_transaction: bool = False,
    previous_failures: int = 0,
    network_type: str = "good",     # good / weak / unknown
    time_of_day_hour: int = 12,
    card_age_days: int = 365
) -> FailureRisk:
    """
    Predict the risk of a payment failing before attempting it.
    """
    score = 0
    reasons = []

    # Payment method risk
    method_risk = {
        "upi": 5, "card": 15, "netbanking": 20, "wallet": 8, "emi": 25
    }
    score += method_risk.get(payment_method.lower(), 15)
    if payment_method.lower() == "netbanking":
        reasons.append("Netbanking has higher timeout failure rates")
    if payment_method.lower() == "emi":
        reasons.append("EMI transactions need extra bank approval steps")

    # High amount risk
    if amount > 50000:
        score += 20
        reasons.append(f"High amount (₹{amount:,.0f}) may trigger bank security checks")
    elif amount > 10000:
        score += 8

    # First transaction risk
    if is_first_transaction:
        score += 15
        reasons.append("First-time customer — no trust history with bank")

    # Previous failures
    if previous_failures >= 3:
        score += 30
        reasons.append(f"{previous_failures} previous failures — possible card/account issue")
    elif previous_failures >= 1:
        score += 12
        reasons.append(f"{previous_failures} previous failed attempt(s)")

    # Network quality
    if network_type == "weak":
        score += 20
        reasons.append("Weak network detected — high timeout risk")
    elif network_type == "unknown":
        score += 8

    # Time of day (banks do maintenance late night)
    if time_of_day_hour >= 0 and time_of_day_hour < 4:
        score += 15
        reasons.append("Late night transaction — bank server maintenance window")

    # New card risk
    if card_age_days < 30:
        score += 10
        reasons.append("Newly issued card — banks flag these more often")

    score = min(100, score)

    if score >= 60:
        level = "high"
        action = "Suggest alternate payment method (UPI) or retry in 5 minutes"
    elif score >= 30:
        level = "medium"
        action = "Show backup payment option as a fallback link"
    else:
        level = "low"
        action = "Proceed normally"

    if not reasons:
        reasons.append("No major risk factors detected")

    return FailureRisk(
        risk_score=round(score, 1),
        risk_level=level,
        reasons=reasons,
        suggested_action=action
    )


def batch_predict(transactions: list) -> list:
    """Run risk prediction on a list of transaction dicts."""
    results = []
    for t in transactions:
        risk = predict_failure_risk(
            payment_method=t.get("payment_method", "card"),
            amount=t.get("amount", 0),
            is_first_transaction=t.get("is_first_transaction", False),
            previous_failures=t.get("previous_failures", 0),
            network_type=t.get("network_type", "good"),
            time_of_day_hour=t.get("hour", 12),
            card_age_days=t.get("card_age_days", 365)
        )
        results.append({
            "transaction_id": t.get("transaction_id", "N/A"),
            "amount": t.get("amount", 0),
            "payment_method": t.get("payment_method", "card"),
            "risk_score": risk.risk_score,
            "risk_level": risk.risk_level,
            "reasons": risk.reasons,
            "suggested_action": risk.suggested_action
        })
    return results


if __name__ == "__main__":
    tests = [
        {"id": "T1", "method": "card", "amount": 75000, "first": True, "fails": 0, "net": "good", "hour": 14, "card_age": 10},
        {"id": "T2", "method": "upi", "amount": 500, "first": False, "fails": 0, "net": "good", "hour": 11, "card_age": 365},
        {"id": "T3", "method": "netbanking", "amount": 20000, "first": False, "fails": 3, "net": "weak", "hour": 2, "card_age": 200},
    ]
    print("=" * 55)
    print("PayGuard — Failure Predictor Test")
    print("=" * 55)
    for t in tests:
        r = predict_failure_risk(t["method"], t["amount"], t["first"], t["fails"], t["net"], t["hour"], t["card_age"])
        print(f"\n{t['id']} | {t['method']} | ₹{t['amount']}")
        print(f"Risk: {r.risk_level.upper()} ({r.risk_score}/100)")
        print(f"Reasons: {r.reasons}")
        print(f"Action: {r.suggested_action}")
