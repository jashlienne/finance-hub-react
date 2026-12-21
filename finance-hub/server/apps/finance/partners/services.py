from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.finance.approvals.domain import assert_maker_checker
from apps.finance.hub.access import Capability
from apps.finance.hub.base import FinanceService

from .models import PartnerBankAccount


class BankAccountService(FinanceService):
    def request_change(self, *, partner, bank_name, account_holder, account_number):
        self._require(Capability.REQUEST_BANK_CHANGE)
        with transaction.atomic():
            account = PartnerBankAccount.objects.create(
                partner=partner, bank_name=bank_name, account_holder=account_holder,
                account_number=account_number, account_last4=account_number[-4:],
                requested_by=self._actor,
                hold_until=timezone.now() + timedelta(hours=settings.BANK_CHANGE_HOLD_HOURS),
            )
            self._audit("partner.bank_change_requested", target=account)
        return account

    def confirm_change(self, account):
        """A second person confirms after calling the payee back on the number already on file."""
        self._require(Capability.CONFIRM_BANK_CHANGE)
        assert_maker_checker(account.requested_by_id, self._actor.pk)
        with transaction.atomic():
            PartnerBankAccount.objects.filter(partner=account.partner, is_current=True).update(is_current=False)
            account.is_verified = True
            account.is_current = True
            account.verified_by = self._actor
            account.save()
            self._audit("partner.bank_change_confirmed", target=account)
        return account
