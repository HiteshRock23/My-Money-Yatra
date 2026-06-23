"""App configuration for the expenses app."""

from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    """Configuration class for the expenses app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "expenses"
