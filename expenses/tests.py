"""Tests for the expenses app."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from expenses.models import Balance, Expense, Income, Category, IncomeCategory

User = get_user_model()


class ExpenseIncomeBalanceTests(TestCase):
    """Test suite for verifying that expenses and incomes correctly update the user's balance."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username="testuser", password="password123"
        )
        self.balance = Balance.objects.create(
            user=self.user, initial_amount=1000.00, current_amount=1000.00
        )
        self.expense_category = Category.objects.create(
            user=self.user, name="Food", description="Food expenses"
        )
        self.income_category = IncomeCategory.objects.create(
            user=self.user, name="Salary", description="Monthly salary"
        )
        self.client.login(username="testuser", password="password123")

    def test_add_expense_updates_balance(self):
        """Test that adding an expense subtracts from the balance."""
        response = self.client.post(
            "/expenses/add-expense/",
            {
                "amount": 200.00,
                "category": self.expense_category.id,
                "date": "2025-01-01",
                "description": "Lunch",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects on success

        # Verify balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 800.00)

        # Verify expense was created
        self.assertTrue(Expense.objects.filter(user=self.user, amount=200.00).exists())

    def test_add_income_updates_balance(self):
        """Test that adding income adds to the balance."""
        response = self.client.post(
            "/expenses/add-income/",
            {
                "amount": 500.00,
                "category": self.income_category.id,
                "date": "2025-01-01",
                "description": "Bonus",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects on success

        # Verify balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1500.00)

        # Verify income was created
        self.assertTrue(Income.objects.filter(user=self.user, amount=500.00).exists())
