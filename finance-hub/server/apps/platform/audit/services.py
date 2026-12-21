from .models import AuditLog


class AuditService:
    """Write-only facade over the audit log."""

    def record(self, *, actor, action, target=None, metadata=None, outcome="success", ip_address=None):
        target_type = target.__class__.__name__ if target is not None else ""
        target_id = str(getattr(target, "pk", "")) if target is not None else ""
        return AuditLog.objects.create(
            actor=actor if getattr(actor, "pk", None) else None,
            action=action,
            target_type=target_type,
            target_id=target_id,
            outcome=outcome,
            metadata=metadata or {},
            ip_address=ip_address,
        )
