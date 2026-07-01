"""
App configuration for expenses.
"""

from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    """ExpensesConfig model."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "expenses"
