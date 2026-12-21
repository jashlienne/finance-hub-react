from django.db import models

from apps.platform.core.models import BaseModel


class WebhookEvent(BaseModel):
    """Idempotency: the same gateway event is processed once, even if the gateway sends it twice."""

    gateway = models.CharField(max_length=20)
    event_id = models.CharField(max_length=120)
    payload = models.JSONField(default=dict)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["gateway", "event_id"], name="uniq_webhook_event")]
