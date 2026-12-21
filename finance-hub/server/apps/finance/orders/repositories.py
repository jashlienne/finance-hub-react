from apps.platform.core.repositories import BaseRepository

from .models import OrderSnapshot


class OrderRepository(BaseRepository):
    model = OrderSnapshot

    def with_lifecycle(self):
        return self.model.objects.select_related("lifecycle", "partner")

    def in_range(self, start=None, end=None):
        qs = self.with_lifecycle()
        if start:
            qs = qs.filter(ordered_at__date__gte=start)
        if end:
            qs = qs.filter(ordered_at__date__lte=end)
        return qs

    def next_ref(self, year: int) -> str:
        """Simple counter per year. Replace with a database sequence before high volume."""
        return f"MAK-{year}-{1000 + self.model.objects.filter(order_ref__startswith=f'MAK-{year}-').count() + 1}"
