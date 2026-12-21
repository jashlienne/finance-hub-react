from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from apps.platform.core.enums import Module, Role, as_choices
from apps.platform.core.models import BaseModel


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """One account for the whole hub. What the person can do is decided per module (ModuleRole)."""

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)   # Django admin access only

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        ordering = ["email"]

    def __str__(self):
        return self.email

    def role_for(self, module):
        """Role in a module, or None. A Django superuser is the boss in every module."""
        if self.is_superuser:
            return Role.SUPERADMIN.value
        cache = self.__dict__.setdefault("_module_role_cache", {})
        key = str(module)
        if key not in cache:
            cache[key] = self.module_roles.filter(module=key).values_list("role", flat=True).first()
        return cache[key]


class ModuleRole(BaseModel):
    """A user can be finance staff in Finance and just a viewer in CRM. Modules stay independent."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="module_roles")
    module = models.CharField(max_length=20, choices=as_choices(Module))
    role = models.CharField(max_length=20, choices=as_choices(Role))

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "module"], name="uniq_user_module_role")]

    def __str__(self):
        return f"{self.user} - {self.module}: {self.role}"
