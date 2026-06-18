"""
Unit tests for the expenses application.
"""

from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from expenses.models import Balance, Expense, Category, Income, IncomeCategory

User = get_user_model()


class TransactionAtomicityTestCase(TestCase):
    """
    Test cases to ensure transaction atomicity for operations involving balances.
    """

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal("1000.00"), current_amount=Decimal("1000.00"))
        self.expense_category = Category.objects.create(user=self.user, name="Food", description="Food expenses")
        self.income_category = IncomeCategory.objects.create(user=self.user, name="Salary", description="Monthly Salary")

    def test_add_expense_updates_balance(self):
        """Test that creating an Expense correctly updates the Balance model."""
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            "/expenses/add-expense/",
            {
                "amount": "100.00",
                "category": self.expense_category.id,
                "description": "Lunch",
                "recipient": "Restaurant",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects to dashboard on success

        # Check that expense was created
        self.assertEqual(Expense.objects.count(), 1)
        expense = Expense.objects.first()
        self.assertEqual(expense.amount, Decimal("100.00"))

        # Check that balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("900.00"))

    def test_add_income_updates_balance(self):
        """Test that creating an Income correctly updates the Balance model."""
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            "/expenses/add-income/",
            {
                "amount": "500.00",
                "category": self.income_category.id,
                "description": "Bonus",
                "source": "Company",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects to dashboard on success

        # Check that income was created
        self.assertEqual(Income.objects.count(), 1)
        income = Income.objects.first()
        self.assertEqual(income.amount, Decimal("500.00"))

        # Check that balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1500.00"))
