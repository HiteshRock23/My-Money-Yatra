"""
Unit tests for expenses app.
"""

from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Balance, SavingsGoal, Expense, Category

User = get_user_model()


class TestModels(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.category = Category.objects.create(user=self.user, name="Test Category")

    def test_balance_creation(self):
        balance = Balance.objects.create(user=self.user, initial_amount=Decimal("100.00"), current_amount=Decimal("100.00"))
        self.assertEqual(balance.initial_amount, Decimal("100.00"))
        self.assertEqual(balance.current_amount, Decimal("100.00"))
        self.assertEqual(balance.user, self.user)
        self.assertEqual(str(balance), f"{self.user.username}'s Balance - 100.00")

    def test_savings_goal_thresholds(self):
        goal = SavingsGoal.objects.create(
            user=self.user,
            title="New Phone",
            target_amount=Decimal("1000.00"),
            current_amount=Decimal("1000.00"),
            end_date=timezone.now().date(),
            achieved=True,
        )
        self.assertEqual(goal.target_amount, Decimal("1000.00"))
        self.assertEqual(goal.current_amount, Decimal("1000.00"))
        self.assertTrue(goal.achieved)

    def test_expense_creation(self):
        expense = Expense.objects.create(user=self.user, amount=Decimal("50.00"), category=self.category, description="Test expense")
        self.assertEqual(expense.amount, Decimal("50.00"))
        self.assertEqual(expense.category, self.category)
        self.assertEqual(expense.description, "Test expense")
        self.assertIsNotNone(expense.date)
