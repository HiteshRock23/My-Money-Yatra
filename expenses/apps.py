"""
App configuration for the expenses application.
"""

from django.apps import AppConfig


class ExpensesConfig(AppConfig):
    """
    Configuration class for the expenses application.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "expenses"
