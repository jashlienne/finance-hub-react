"""
One approval engine, many things to approve. Each module registers what should happen
after a decision, so approvals never import expenses/refunds/payouts (no circular code,
no copy-pasted approval logic).
"""
from typing import Callable, Dict

_HANDLERS: Dict[str, Callable] = {}


def register_outcome_handler(kind, handler: Callable) -> None:
    _HANDLERS[str(kind)] = handler


def dispatch_outcome(request) -> None:
    handler = _HANDLERS.get(str(request.kind))
    if handler:
        handler(request)
