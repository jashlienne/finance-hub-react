import uuid

from django.db import models

from apps.platform.core.exceptions import ImmutableRecordError


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class BaseModel(UUIDModel, TimeStampedModel):
    """Default for normal, editable records."""

    class Meta:
        abstract = True


class AppendOnlyQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise ImmutableRecordError("Append-only records cannot be updated.")

    def bulk_update(self, objs, fields, batch_size=None):
        raise ImmutableRecordError("Append-only records cannot be updated.")

    def delete(self):
        raise ImmutableRecordError("Append-only records cannot be deleted.")


class AppendOnlyModel(UUIDModel):
    """
    Ledger and audit rows. Insert only. Fix mistakes with a new (adjusting) row.
    Enforced here in code AND in PostgreSQL by db/post_migrate/lock_ledger_tables.sql.
    """

    created_at = models.DateTimeField(auto_now_add=True)

    objects = AppendOnlyQuerySet.as_manager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ImmutableRecordError(f"{self.__class__.__name__} is append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ImmutableRecordError(f"{self.__class__.__name__} is append-only.")
