import unittest

from apps.finance.approvals.domain import assert_maker_checker, ensure_pending
from apps.platform.core.exceptions import InvalidStateError, MakerCheckerViolation


class ApprovalDomainTests(unittest.TestCase):
    def test_same_person_cannot_approve(self):
        with self.assertRaises(MakerCheckerViolation):
            assert_maker_checker("u1", "u1")

    def test_different_person_ok(self):
        assert_maker_checker("u1", "u2")

    def test_cannot_decide_twice(self):
        ensure_pending("pending")
        with self.assertRaises(InvalidStateError):
            ensure_pending("approved")


if __name__ == "__main__":
    unittest.main()
