from apps.finance.expenses.repositories import ExpenseRepository
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService
from apps.finance.orders.presenters import hide_profit, order_row
from apps.finance.orders.repositories import OrderRepository

from .domain import orders_csv, summarize, visible_summary


class ReportService(FinanceService):
    def __init__(self, actor, policy=None, orders=None, expenses=None):
        super().__init__(actor, policy)
        self._orders = orders or OrderRepository()
        self._expenses = expenses or ExpenseRepository()

    def summary(self, start=None, end=None) -> dict:
        self._require(Capability.VIEW_DASHBOARD)
        orders = [o.financials() for o in self._orders.in_range(start, end)]
        opex = self._expenses.approved_total(start, end)
        return visible_summary(summarize(orders, opex), self._can(Capability.VIEW_PROFIT_AND_CASH))

    def export_orders_csv(self, start=None, end=None) -> str:
        self._require(Capability.EXPORT_DATA)
        from apps.finance.orders.api.views import meta_of   # one place builds the row meta

        can_profit = self._can(Capability.VIEW_PROFIT_AND_CASH)
        rows = [order_row(meta_of(o), o.financials()) for o in self._orders.in_range(start, end)]
        if not can_profit:
            rows = [hide_profit(r) for r in rows]
        self._audit("report.export_orders", metadata={"rows": len(rows), "start": str(start), "end": str(end)})
        return orders_csv(rows)
