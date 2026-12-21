"""
Reconciliation, written once.

  ReconciliationEngine  = match statement lines to our orders (pluggable strategies)
  ProviderRule          = what "good", "mismatch" or "alert" means for ONE provider

Adding a provider = one parser + one rule + one line in providers.py. No engine or screen changes.
Pure Python, no Django.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from apps.finance.orders.domain import money

from .enums import Provider, ReconStatus
from .matching import Entry, MatchingPipeline, ReferenceOnlyMatcher
from .statements.base import StatementLine

ZERO = Decimal("0.00")


@dataclass(frozen=True)
class OrderView:
    order_ref: str
    total_amount: Decimal       # what the customer paid
    delivery_fee: Decimal       # what the customer paid for delivery


@dataclass(frozen=True)
class Verdict:
    status: ReconStatus
    expected_amount: Optional[Decimal] = None
    variance: Optional[Decimal] = None
    delivery_margin: Optional[Decimal] = None


@dataclass(frozen=True)
class ReconResult:
    line: StatementLine
    matched: bool
    status: ReconStatus
    expected_amount: Optional[Decimal]
    variance: Optional[Decimal]
    delivery_margin: Optional[Decimal]
    strategy: str
    confidence: float


class ProviderRule(ABC):
    provider: Provider
    archivable: frozenset = frozenset()     # statuses that need no human attention

    @abstractmethod
    def judge(self, line: StatementLine, order: Optional[OrderView]) -> Verdict:
        ...

    def lifecycle_updates(self, result: ReconResult) -> dict:
        """Fields to write on the order's lifecycle row after a match. {} = nothing."""
        return {}


class TngRule(ProviderRule):
    provider = Provider.TNG
    archivable = frozenset({ReconStatus.MATCHED})

    def __init__(self, tolerance=Decimal("0.05"), default_mdr_rate=Decimal("0.012")):
        self.tolerance = tolerance
        self.default_mdr_rate = default_mdr_rate

    def judge(self, line, order):
        if order is None:
            return Verdict(ReconStatus.UNMATCHED_IN_DB)
        variance = money(line.amount - order.total_amount)
        status = ReconStatus.AMOUNT_MISMATCH if abs(variance) > self.tolerance else ReconStatus.MATCHED
        return Verdict(status, expected_amount=order.total_amount, variance=variance)

    def lifecycle_updates(self, result):
        if not result.matched:
            return {}
        fee = result.line.fee if result.line.fee is not None else money(result.line.amount * self.default_mdr_rate)
        return {"tng_status": result.status.value, "tng_transaction_id": result.line.external_id, "tng_mdr_actual": fee}


class LalamoveRule(ProviderRule):
    provider = Provider.LALAMOVE
    archivable = frozenset({ReconStatus.MATCHED_PROFITABLE, ReconStatus.MATCHED_SUBSIDIZED})

    def __init__(self, surcharge_min=Decimal("2.00"), surcharge_ratio=Decimal("0.20"), subsidy_tolerance=Decimal("0.05")):
        self.surcharge_min = surcharge_min
        self.surcharge_ratio = surcharge_ratio
        self.subsidy_tolerance = subsidy_tolerance

    def judge(self, line, order):
        if order is None:
            return Verdict(ReconStatus.UNMATCHED_IN_DB, delivery_margin=money(-line.amount))
        margin = money(order.delivery_fee - line.amount)
        if line.surcharge >= self.surcharge_min and line.surcharge > line.base * self.surcharge_ratio:
            status = ReconStatus.SURCHARGE_ALERT
        elif margin < -self.subsidy_tolerance:
            status = ReconStatus.MATCHED_SUBSIDIZED
        else:
            status = ReconStatus.MATCHED_PROFITABLE
        return Verdict(status, expected_amount=order.delivery_fee, delivery_margin=margin)

    def lifecycle_updates(self, result):
        if not result.matched:
            return {}
        return {"lalamove_cost": result.line.amount, "delivery_ref": result.line.external_id,
                "delivery_recon_status": result.status.value}


class ReconciliationEngine:
    def __init__(self, rule: ProviderRule, pipeline: MatchingPipeline = None):
        self._rule = rule
        self._pipeline = pipeline or MatchingPipeline([ReferenceOnlyMatcher()])

    def run(self, orders, lines) -> list:
        orders = list(orders)
        lines = list(lines)
        by_ref = {o.order_ref: o for o in orders}
        left = [Entry(o.order_ref, o.total_amount, key=o.order_ref) for o in orders]
        right = [Entry(l.order_ref, l.amount, key=str(i)) for i, l in enumerate(lines)]
        outcome = self._pipeline.run(left, right)
        hit = {int(m.right.key): m for m in outcome.matches}

        results = []
        for i, line in enumerate(lines):
            match = hit.get(i)
            order = by_ref.get(match.left.key) if match else None
            verdict = self._rule.judge(line, order)
            results.append(ReconResult(
                line=line, matched=order is not None, status=verdict.status, expected_amount=verdict.expected_amount,
                variance=verdict.variance, delivery_margin=verdict.delivery_margin,
                strategy=match.strategy if match else "none", confidence=match.confidence if match else 0.0,
            ))
        return results


def summarize_results(results) -> dict:
    """Numbers for the header tiles of the workbench. Same for every provider."""
    results = list(results)
    by_status = {}
    for r in results:
        by_status[r.status.value] = by_status.get(r.status.value, 0) + 1
    return {
        "rows": len(results),
        "by_status": by_status,
        "total_amount": sum((r.line.amount for r in results), ZERO),
        "total_fee": sum((r.line.fee for r in results if r.line.fee is not None), ZERO),
        "total_surcharge": sum((r.line.surcharge for r in results), ZERO),
        "total_margin": sum((r.delivery_margin for r in results if r.delivery_margin is not None and r.matched), ZERO),
        "needs_attention": sum(1 for r in results if r.status not in (ReconStatus.MATCHED, ReconStatus.MATCHED_PROFITABLE)),
    }
