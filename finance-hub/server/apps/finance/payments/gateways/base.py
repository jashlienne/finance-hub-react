from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class SettlementLine:
    gateway_ref: str
    amount: Decimal
    fee_amount: Decimal


@dataclass(frozen=True)
class GatewayRefundResult:
    success: bool
    gateway_ref: str = ""
    message: str = ""


class PaymentGateway(ABC):
    """Everything the finance module needs from a payment provider. TNG is one implementation."""

    name: str

    @abstractmethod
    def verify_webhook(self, headers: dict, body: bytes) -> bool:
        ...

    @abstractmethod
    def parse_settlement_file(self, content: bytes) -> list:
        """Return a list of SettlementLine."""

    @abstractmethod
    def refund(self, gateway_ref: str, amount: Decimal) -> GatewayRefundResult:
        ...
