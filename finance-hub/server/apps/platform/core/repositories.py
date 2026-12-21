from typing import Generic, Optional, TypeVar

from apps.platform.core.exceptions import NotFoundError

T = TypeVar("T")


class BaseRepository(Generic[T]):
    """
    The only place that builds queries for a model. Services use repositories,
    so the ORM stays an implementation detail and queries stay in one place.
    Subclass and set `model`.
    """

    model = None

    def get(self, **filters) -> T:
        try:
            return self.model.objects.get(**filters)
        except self.model.DoesNotExist as exc:
            raise NotFoundError(f"{self.model.__name__} not found: {filters}") from exc

    def find(self, **filters) -> Optional[T]:
        return self.model.objects.filter(**filters).first()

    def filter(self, **filters):
        return self.model.objects.filter(**filters)

    def exists(self, **filters) -> bool:
        return self.model.objects.filter(**filters).exists()

    def add(self, **fields) -> T:
        return self.model.objects.create(**fields)
