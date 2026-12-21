from decimal import Decimal

from apps.platform.core.exceptions import ValidationDomainError

from .base import CsvStatementParser, StatementLine, parse_amount


class TngStatementParser(CsvStatementParser):
    """TransactionId, OrderReference, GrossAmount are required. MdrAmount and SettlementDate are optional."""

    required_columns = ("TransactionId", "OrderReference", "GrossAmount")

    def build_line(self, cell):
        gross = parse_amount(cell("GrossAmount"), label="GrossAmount")
        if gross is None:
            raise ValidationDomainError("GrossAmount is empty.")
        return StatementLine(
            external_id=cell("TransactionId"), order_ref=cell("OrderReference"),
            occurred_on=cell("SettlementDate"), amount=gross, fee=parse_amount(cell("MdrAmount"), label="MdrAmount"),
        )
