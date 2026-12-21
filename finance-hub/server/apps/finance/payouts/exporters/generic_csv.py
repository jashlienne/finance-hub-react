import csv
import io

from .base import BankFileExporter


class GenericCsvExporter(BankFileExporter):
    FIELDS = ["payee", "bank_name", "account_number", "amount", "reference"]

    def export(self, rows):
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=self.FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in self.FIELDS})
        return buffer.getvalue()
