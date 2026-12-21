"""
Who may do what, per module. No Django import.

- Policy is the abstraction. RoleBasedPolicy is today's implementation.
- Each module (finance, crm, itsm) REGISTERS its own role -> capability map once.
  Platform code never needs to know any module's capabilities, so nothing is repeated
  and modules stay independent.
"""
from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Mapping

from .enums import Role
from .exceptions import PermissionDeniedError

CapabilityMap = Mapping[Role, frozenset]
_REGISTRY: Dict[str, CapabilityMap] = {}


def _val(item):
    return item.value if isinstance(item, Enum) else str(item)


def register_module_capabilities(module, mapping: CapabilityMap) -> None:
    _REGISTRY[_val(module)] = mapping


def registered_modules():
    return sorted(_REGISTRY)


def capabilities_for(module, role) -> frozenset:
    """Capability VALUES (plain strings) a role has in a module."""
    try:
        role = Role(role)
    except ValueError:
        return frozenset()
    return frozenset(_val(c) for c in _REGISTRY.get(_val(module), {}).get(role, frozenset()))


class Policy(ABC):
    @abstractmethod
    def can(self, capability) -> bool:
        ...

    def require(self, capability) -> None:
        if not self.can(capability):
            raise PermissionDeniedError(f"Not allowed: {_val(capability)}")


class DenyAllPolicy(Policy):
    def can(self, capability) -> bool:
        return False


class RoleBasedPolicy(Policy):
    def __init__(self, role, mapping: CapabilityMap):
        self._role = Role(role)
        self._granted = frozenset(_val(c) for c in mapping.get(self._role, frozenset()))

    def can(self, capability) -> bool:
        return _val(capability) in self._granted

    @property
    def granted(self) -> frozenset:
        return self._granted


def policy_for(actor, module) -> Policy:
    role = actor.role_for(module) if hasattr(actor, "role_for") else None
    if role is None:
        return DenyAllPolicy()
    return RoleBasedPolicy(role, _REGISTRY.get(_val(module), {}))
