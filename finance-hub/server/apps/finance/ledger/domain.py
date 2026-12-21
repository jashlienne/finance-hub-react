"""Pure ledger rules. No Django."""
from dataclasses import dataclass
from decimal import Decimal

from apps.platform.core.exceptions import UnbalancedEntryError, ValidationDomainError

from .enums import EntrySide

TWO_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class LineSpec:
    account_code: str
    side: str
    amount: Decimal
    memo: str = ""


def validate_lines(lines):
    """A valid entry has 2+ lines, positive 2-decimal amounts, and debits == credits."""
    lines = list(lines)
    if len(lines) < 2:
        raise UnbalancedEntryError("An entry needs at least two lines.")
    debit = Decimal("0")
    credit = Decimal("0")
    for line in lines:
        if line.side not in (EntrySide.DEBIT.value, EntrySide.CREDIT.value):
            raise ValidationDomainError(f"Bad side: {line.side}")
        if not isinstance(line.amount, Decimal):
            raise ValidationDomainError("Amounts must be Decimal, never float.")
        if line.amount <= 0 or line.amount != line.amount.quantize(TWO_PLACES):
            raise ValidationDomainError(f"Amount must be positive with 2 decimals: {line.amount}")
        if line.side == EntrySide.DEBIT.value:
            debit += line.amount
        else:
            credit += line.amount
    if debit != credit:
        raise UnbalancedEntryError(f"Debits {debit} do not equal credits {credit}.")
    return debit


def reverse_lines(lines):
    """Opposite sides, same amounts: the only way to 'undo' a posted entry."""
    flip = {EntrySide.DEBIT.value: EntrySide.CREDIT.value, EntrySide.CREDIT.value: EntrySide.DEBIT.value}
    return [LineSpec(l.account_code, flip[l.side], l.amount, f"Reversal: {l.memo}".strip()) for l in lines]
