"""Pure payout rules. No Django."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

ZERO = Decimal("0.00")


@dataclass(frozen=True)
class PayoutLineView:
    payee: str
    net: Decimal
    bank_verified: bool
    bank_on_hold: bool


def hold_reason(*, net: Decimal, bank_verified: bool, bank_on_hold: bool) -> Optional[str]:
    """Why money must NOT go out yet. None means it is fine to pay."""
    if net <= 0:
        return "Net amount is not positive"
    if not bank_verified:
        return "No verified bank details"
    if bank_on_hold:
        return "Bank details recently changed"
    return None


def split_ready_and_held(lines):
    """Lines without verified, non-held bank details are held out of the batch, never paid."""
    ready, held = [], []
    for line in lines:
        reason = hold_reason(net=line.net, bank_verified=line.bank_verified, bank_on_hold=line.bank_on_hold)
        (held if reason else ready).append((line, reason))
    return [l for l, _ in ready], [(l, r) for l, r in held]


@dataclass(frozen=True)
class PayableOrder:
    order_ref: str
    partner_id: str
    partner_name: str
    partner_share: Decimal


def summarize_partner_payables(orders, bank_state=None) -> list:
    """
    One row per partner: how much we owe them across their unpaid orders.
    bank_state: {partner_id: (verified, on_hold)}. Partners with no entry are treated as unverified.
    """
    bank_state = bank_state or {}
    groups = {}
    for o in orders:
        g = groups.setdefault(o.partner_id, {"partner_id": o.partner_id, "partner_name": o.partner_name,
                                             "order_count": 0, "amount": ZERO})
        g["order_count"] += 1
        g["amount"] += o.partner_share
    rows = []
    for g in groups.values():
        verified, on_hold = bank_state.get(g["partner_id"], (False, False))
        reason = hold_reason(net=g["amount"], bank_verified=verified, bank_on_hold=on_hold)
        rows.append({**g, "can_pay": reason is None, "hold_reason": reason or ""})
    return sorted(rows, key=lambda r: -r["amount"])
