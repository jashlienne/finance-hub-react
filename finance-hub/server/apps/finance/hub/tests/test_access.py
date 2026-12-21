import unittest

from apps.finance.hub.access import Capability as C, FINANCE_ROLE_CAPABILITIES as ROLES
from apps.platform.core.enums import Role


class AccessTests(unittest.TestCase):
    def test_boss_has_every_capability(self):
        self.assertEqual(ROLES[Role.SUPERADMIN], frozenset(C))

    def test_finance_staff_cannot_see_profit_approve_pay_or_export(self):
        staff = ROLES[Role.FINANCE_STAFF]
        for forbidden in (C.VIEW_PROFIT_AND_CASH, C.APPROVE, C.RELEASE_PAYOUT, C.EXPORT_DATA, C.RECORD_ORDER,
                          C.MANAGE_SETTINGS, C.MANAGE_COMMISSION, C.CLOSE_PERIOD, C.VOID_EXPENSE, C.MANAGE_USERS):
            self.assertNotIn(forbidden, staff)

    def test_finance_staff_can_do_daily_work(self):
        staff = ROLES[Role.FINANCE_STAFF]
        for needed in (C.VIEW_DASHBOARD, C.RECONCILE, C.IMPORT_STATEMENT, C.PREPARE_PAYOUT, C.RECORD_EXPENSE):
            self.assertIn(needed, staff)

    def test_it_admin_sees_no_money(self):
        self.assertEqual(ROLES[Role.IT_ADMIN], frozenset({C.MANAGE_TECHNICAL_SETUP}))

    def test_nobody_but_boss_can_release_payouts_or_see_profit(self):
        for role, caps in ROLES.items():
            if role != Role.SUPERADMIN:
                self.assertNotIn(C.RELEASE_PAYOUT, caps, role)
                self.assertNotIn(C.VIEW_PROFIT_AND_CASH, caps, role)

    def test_every_role_is_covered(self):
        self.assertEqual(set(ROLES), set(Role))


if __name__ == "__main__":
    unittest.main()
