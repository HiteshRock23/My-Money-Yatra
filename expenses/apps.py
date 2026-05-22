"""Module providing classes and methods for the app."""

from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    """Class representing ExpensesConfig."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "expenses"
