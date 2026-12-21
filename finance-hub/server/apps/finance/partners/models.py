from django.conf import settings
from django.db import models

from apps.platform.core.enums import as_choices
from apps.platform.core.models import BaseModel, EncryptedTextField

from .enums import PartnerType


class Partner(BaseModel):
    partner_type = models.CharField(max_length=10, choices=as_choices(PartnerType))
    display_name = models.CharField(max_length=150)
    tax_id = EncryptedTextField(blank=True)                     # encrypted once FernetCipher is enabled
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="partner")
    is_active = models.BooleanField(default=True)


class PartnerBankAccount(BaseModel):
    partner = models.ForeignKey(Partner, on_delete=models.PROTECT, related_name="bank_accounts")
    bank_name = models.CharField(max_length=80)
    account_holder = EncryptedTextField()
    account_number = EncryptedTextField()
    account_last4 = models.CharField(max_length=4)             # searchable/maskable helper, safe to display
    is_verified = models.BooleanField(default=False)
    is_current = models.BooleanField(default=False)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    hold_until = models.DateTimeField(null=True, blank=True)    # not used for payouts before this time
