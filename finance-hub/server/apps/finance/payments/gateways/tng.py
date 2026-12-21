from decimal import Decimal

from .base import GatewayRefundResult, PaymentGateway


class TngGateway(PaymentGateway):
    """TODO: implement against the TNG API / settlement file format."""

    name = "tng"

    def verify_webhook(self, headers: dict, body: bytes) -> bool:
        raise NotImplementedError

    def parse_settlement_file(self, content: bytes) -> list:
        raise NotImplementedError

    def refund(self, gateway_ref: str, amount: Decimal) -> GatewayRefundResult:
        raise NotImplementedError
