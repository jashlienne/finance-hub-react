"""
The one registry of reconciliation providers. The API, the service and the frontend labels all read it.
To add a provider (a second gateway, a second courier): write its parser and rule, then register it here.
"""
from dataclasses import dataclass

from apps.platform.core.exceptions import NotFoundError

from .domain import LalamoveRule, ProviderRule, TngRule
from .enums import Provider
from .statements.base import CsvStatementParser
from .statements.lalamove import LalamoveStatementParser
from .statements.tng import TngStatementParser


@dataclass(frozen=True)
class ProviderKit:
    provider: Provider
    label: str
    parser: CsvStatementParser
    rule: ProviderRule


_KITS = {}


def register_provider(kit: ProviderKit) -> None:
    _KITS[kit.provider.value] = kit


def get_kit(provider) -> ProviderKit:
    try:
        return _KITS[str(provider)]
    except KeyError as exc:
        raise NotFoundError(f"Unknown provider '{provider}'.") from exc


def all_kits():
    return list(_KITS.values())


register_provider(ProviderKit(Provider.TNG, "Touch 'n Go", TngStatementParser(), TngRule()))
register_provider(ProviderKit(Provider.LALAMOVE, "Lalamove", LalamoveStatementParser(), LalamoveRule()))
