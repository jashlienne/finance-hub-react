"""
Reading a provider's CSV statement. One base class does the work (headers, blanks, numbers, errors);
a provider only says WHICH columns it has and how a row becomes a StatementLine.
"""
import csv
import io
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Optional

from apps.finance.orders.domain import money
from apps.platform.core.exceptions import ValidationDomainError


@dataclass(frozen=True)
class StatementLine:
    external_id: str          # the provider's own id (TNG transaction id, Lalamove order id)
    order_ref: str            # OUR order reference the provider echoes back
    occurred_on: str
    amount: Decimal           # the headline amount the provider says (TNG gross, Lalamove total charged)
    fee: Optional[Decimal] = None        # provider's fee, if the file has one (TNG MDR)
    base: Decimal = Decimal("0.00")      # Lalamove base fare
    surcharge: Decimal = Decimal("0.00")  # Lalamove surcharges
    details: dict = field(default_factory=dict)   # small non-personal extras (vehicle type)


def _norm(header: str) -> str:
    return re.sub(r"[^a-z0-9]", "", header.lower())


def parse_amount(text, *, label="amount") -> Optional[Decimal]:
    """'1,234.50' -> Decimal('1234.50'); '' -> None; 'abc' -> error with a readable message."""
    text = (text or "").strip().replace(",", "")
    if text == "":
        return None
    try:
        return money(Decimal(text))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationDomainError(f"'{text}' is not a valid {label}.") from exc


class CsvStatementParser(ABC):
    required_columns: tuple = ()

    def parse(self, text: str) -> list:
        text = (text or "").lstrip("\ufeff").strip()
        if not text:
            raise ValidationDomainError("The statement is empty.")
        reader = csv.reader(io.StringIO(text))
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ValidationDomainError("The statement is empty.") from exc
        index = {_norm(h): i for i, h in enumerate(header)}
        missing = [c for c in self.required_columns if _norm(c) not in index]
        if missing:
            raise ValidationDomainError(f"Missing column(s): {', '.join(missing)}.")
        lines = []
        for number, row in enumerate(reader, start=2):
            if not any(cell.strip() for cell in row):
                continue

            def cell(name, default="", _row=row):
                i = index.get(_norm(name))
                return _row[i].strip() if i is not None and i < len(_row) else default

            try:
                lines.append(self.build_line(cell))
            except ValidationDomainError as exc:
                raise ValidationDomainError(f"Row {number}: {exc}") from exc
        return lines

    @abstractmethod
    def build_line(self, cell) -> StatementLine:
        """cell(name) returns the text of a column (or '' when the file does not have it)."""
