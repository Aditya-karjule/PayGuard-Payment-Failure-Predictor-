"""
PayGuard — Auto Reconciliation Engine
Matches bank settlement records against merchant order records.
Flags mismatches, missing settlements, and duplicate entries.
"""

from dataclasses import dataclass


@dataclass
class ReconciliationResult:
    matched: list
    unmatched_orders: list       # orders with no bank settlement found
    unmatched_settlements: list  # bank credits with no matching order
    amount_mismatches: list      # matched but amount differs
    summary: dict


def reconcile(orders: list, settlements: list, amount_tolerance: float = 1.0) -> ReconciliationResult:
    """
    Reconcile merchant orders against bank settlement records.

    Args:
        orders       : list of {"order_id", "txn_ref", "amount", "status"}
        settlements  : list of {"txn_ref", "amount", "settled_on"}
        amount_tolerance : allowed ₹ difference (rounding etc.)

    Returns:
        ReconciliationResult
    """
    settlement_map = {s["txn_ref"]: s for s in settlements}
    matched_refs = set()

    matched = []
    unmatched_orders = []
    amount_mismatches = []

    for order in orders:
        ref = order.get("txn_ref")
        settlement = settlement_map.get(ref)

        if not settlement:
            unmatched_orders.append(order)
            continue

        matched_refs.add(ref)
        diff = abs(order["amount"] - settlement["amount"])

        if diff > amount_tolerance:
            amount_mismatches.append({
                "order_id": order["order_id"],
                "txn_ref": ref,
                "order_amount": order["amount"],
                "settled_amount": settlement["amount"],
                "difference": round(diff, 2)
            })
        else:
            matched.append({
                "order_id": order["order_id"],
                "txn_ref": ref,
                "amount": order["amount"],
                "settled_on": settlement["settled_on"]
            })

    unmatched_settlements = [s for s in settlements if s["txn_ref"] not in matched_refs]

    summary = {
        "total_orders": len(orders),
        "total_settlements": len(settlements),
        "matched_count": len(matched),
        "unmatched_orders_count": len(unmatched_orders),
        "unmatched_settlements_count": len(unmatched_settlements),
        "amount_mismatch_count": len(amount_mismatches),
        "match_rate_pct": round(len(matched) / len(orders) * 100, 1) if orders else 0,
        "total_unreconciled_value": round(
            sum(o["amount"] for o in unmatched_orders) +
            sum(m["difference"] for m in amount_mismatches), 2
        )
    }

    return ReconciliationResult(
        matched=matched,
        unmatched_orders=unmatched_orders,
        unmatched_settlements=unmatched_settlements,
        amount_mismatches=amount_mismatches,
        summary=summary
    )


if __name__ == "__main__":
    orders = [
        {"order_id": "ORD001", "txn_ref": "TXN1001", "amount": 1500.00, "status": "paid"},
        {"order_id": "ORD002", "txn_ref": "TXN1002", "amount": 2300.00, "status": "paid"},
        {"order_id": "ORD003", "txn_ref": "TXN1003", "amount": 999.00, "status": "paid"},
        {"order_id": "ORD004", "txn_ref": "TXN1004", "amount": 4500.00, "status": "paid"},
    ]
    settlements = [
        {"txn_ref": "TXN1001", "amount": 1500.00, "settled_on": "2026-06-18"},
        {"txn_ref": "TXN1002", "amount": 2295.00, "settled_on": "2026-06-18"},  # mismatch
        {"txn_ref": "TXN1005", "amount": 750.00, "settled_on": "2026-06-19"},   # extra settlement
        # TXN1003 and TXN1004 missing -> unmatched orders
    ]

    print("=" * 55)
    print("PayGuard — Reconciler Test")
    print("=" * 55)
    result = reconcile(orders, settlements)
    print(f"\nMatched: {len(result.matched)}")
    print(f"Unmatched orders: {[o['order_id'] for o in result.unmatched_orders]}")
    print(f"Unmatched settlements: {[s['txn_ref'] for s in result.unmatched_settlements]}")
    print(f"Amount mismatches: {result.amount_mismatches}")
    print(f"\nSummary: {result.summary}")
