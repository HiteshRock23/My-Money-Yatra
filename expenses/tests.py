"""
Test suite for expenses application.
"""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Balance, Category, Expense, Income, IncomeCategory

User = get_user_model()


class BalanceUpdateTests(TestCase):
    """Test cases to verify balance updates on financial operations."""

    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password")
        self.client.login(username="testuser", password="password")

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("1000.00"),
            current_amount=Decimal("1000.00"),
        )
        self.expense_category = Category.objects.create(user=self.user, name="Food")
        self.income_category = IncomeCategory.objects.create(user=self.user, name="Salary")

    def test_add_expense_updates_balance(self):
        """Test adding an expense reduces the balance."""
        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "100.00",
                "category": self.expense_category.id,
                "description": "Lunch",
                "date": "2023-10-27",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects to dashboard

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("900.00"))

    def test_edit_expense_updates_balance(self):
        """Test editing an expense correctly recalculates the balance."""
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            category=self.expense_category,
            description="Lunch",
        )
        self.balance.current_amount -= expense.amount
        self.balance.save()

        response = self.client.post(
            reverse("edit_expense", args=[expense.id]),
            {
                "amount": "150.00",
                "category": self.expense_category.id,
                "description": "Fancy Lunch",
            },
        )
        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        # 1000 - 100 + 100 - 150 = 850
        self.assertEqual(self.balance.current_amount, Decimal("850.00"))

    def test_delete_expense_updates_balance(self):
        """Test deleting an expense refunds the balance."""
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            category=self.expense_category,
            description="Lunch",
        )
        self.balance.current_amount -= expense.amount
        self.balance.save()

        response = self.client.post(reverse("delete_expense", args=[expense.id]))
        self.assertEqual(response.status_code, 200)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))

    def test_add_income_updates_balance(self):
        """Test adding income increases the balance."""
        response = self.client.post(
            reverse("add_income"),
            {
                "amount": "500.00",
                "category": self.income_category.id,
                "description": "Bonus",
                "date": "2023-10-27",
            },
        )
        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1500.00"))

    def test_edit_income_updates_balance(self):
        """Test editing income correctly recalculates the balance."""
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("500.00"),
            category=self.income_category,
            description="Bonus",
        )
        self.balance.current_amount += income.amount
        self.balance.save()

        response = self.client.post(
            reverse("edit_income", args=[income.id]),
            {
                "amount": "600.00",
                "category": self.income_category.id,
                "description": "Bigger Bonus",
            },
        )
        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        # 1000 + 500 - 500 + 600 = 1600
        self.assertEqual(self.balance.current_amount, Decimal("1600.00"))

    def test_delete_income_updates_balance(self):
        """Test deleting income reduces the balance."""
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("500.00"),
            category=self.income_category,
            description="Bonus",
        )
        self.balance.current_amount += income.amount
        self.balance.save()

        response = self.client.post(reverse("delete_income", args=[income.id]))
        self.assertEqual(response.status_code, 200)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))
