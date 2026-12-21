"""Pure approval rules. No Django."""
from apps.platform.core.exceptions import InvalidStateError, MakerCheckerViolation

from .enums import ApprovalStatus


def assert_maker_checker(maker_id, checker_id):
    """The person who prepared something can never be the one who approves it."""
    if str(maker_id) == str(checker_id):
        raise MakerCheckerViolation("You cannot approve something you prepared.")


def ensure_pending(status):
    if status != ApprovalStatus.PENDING.value:
        raise InvalidStateError(f"Already decided: {status}")
