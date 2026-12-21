from abc import ABC, abstractmethod


class BankFileExporter(ABC):
    """One subclass per bank format. The payout service never knows which bank."""

    @abstractmethod
    def export(self, rows: list) -> str:
        """rows: list of dicts with payee, bank_name, account_number, amount, reference."""
