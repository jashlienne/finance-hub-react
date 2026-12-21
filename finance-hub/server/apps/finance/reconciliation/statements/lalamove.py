from decimal import Decimal

from apps.platform.core.exceptions import ValidationDomainError

from .base import CsvStatementParser, StatementLine, parse_amount

ZERO = Decimal("0.00")


class LalamoveStatementParser(CsvStatementParser):
    """
    LalamoveOrderId and ClientOrderId are required. TotalCharged falls back to BaseFare + Surcharges.
    Driver names and plate numbers are deliberately NOT stored (not needed for finance; less personal data).
    """

    required_columns = ("LalamoveOrderId", "ClientOrderId")

    def build_line(self, cell):
        base = parse_amount(cell("BaseFare"), label="BaseFare") or ZERO
        surcharge = parse_amount(cell("Surcharges"), label="Surcharges") or ZERO
        total = parse_amount(cell("TotalCharged"), label="TotalCharged")
        if total is None:
            total = base + surcharge
        if total <= 0:
            raise ValidationDomainError("TotalCharged must be more than zero.")
        return StatementLine(
            external_id=cell("LalamoveOrderId"), order_ref=cell("ClientOrderId"), occurred_on=cell("CompletionDate"),
            amount=total, base=base, surcharge=surcharge, details={"vehicle": cell("VehicleType")},
        )
