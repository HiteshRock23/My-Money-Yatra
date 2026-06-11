"""
App configuration for the expenses application.
"""
from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    """AppConfig for the expenses app."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "expenses"
