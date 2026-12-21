from rest_framework.permissions import BasePermission

from apps.platform.core.policies import policy_for


def require_capability(capability, module):
    """Build a DRF permission class: `permission_classes = [require_capability(Capability.X, Module.FINANCE)]`."""

    class _RequiresCapability(BasePermission):
        message = "You do not have access to this."

        def has_permission(self, request, view):
            user = request.user
            return bool(user and user.is_authenticated and policy_for(user, module).can(capability))

    _RequiresCapability.__name__ = f"Requires_{getattr(capability, 'value', capability)}"
    return _RequiresCapability
