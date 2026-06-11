"""
Admin configurations for the expenses application.
"""
from django.contrib import admin
from .models import Category, Expense, SavingsGoal, Balance, Achievement, Feedback


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category."""
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    """Admin configuration for Expense."""
    list_display = ("user", "amount", "category", "description", "date")
    list_filter = ("category", "date")
    search_fields = ("description", "recipient")
    date_hierarchy = "date"


@admin.register(SavingsGoal)
class SavingsGoalAdmin(admin.ModelAdmin):
    """Admin configuration for SavingsGoal."""
    list_display = ("user", "target_amount", "current_amount", "start_date", "end_date", "achieved")
    list_filter = ("achieved", "start_date", "end_date")
    search_fields = ("user__username",)


@admin.register(Balance)
class BalanceAdmin(admin.ModelAdmin):
    """Admin configuration for Balance."""
    list_display = ("user", "initial_amount", "current_amount", "last_updated")
    search_fields = ("user__username",)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    """Admin configuration for Achievement."""
    list_display = ("user", "goal", "medal_type", "date_achieved")
    list_filter = ("medal_type", "date_achieved")
    search_fields = ("user__username", "medal_type")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Admin configuration for Feedback."""
    list_display = ("user", "message", "submitted_at")
    search_fields = ("user__username", "message")
    list_filter = ("submitted_at",)
