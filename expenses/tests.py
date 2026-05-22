"""Module providing classes and methods for the app."""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Balance, Expense, Category, Income, IncomeCategory

User = get_user_model()


class TransactionTests(TestCase):
    """Class representing TransactionTests."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="password123"
        )
        self.client.login(username="testuser", password="password123")

        self.balance = Balance.objects.create(
            user=self.user, initial_amount=1000.00, current_amount=1000.00
        )

        self.category = Category.objects.create(user=self.user, name="Food")
        self.income_category = IncomeCategory.objects.create(
            user=self.user, name="Salary"
        )

    def test_add_expense_updates_balance(self):
        url = reverse("add_expense")
        data = {
            "amount": "100.00",
            "category": self.category.id,
            "description": "Lunch",
            "recipient": "Restaurant",
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        # Verify expense was created
        self.assertEqual(Expense.objects.filter(user=self.user).count(), 1)

        # Verify balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 900.00)

    def test_edit_expense_updates_balance(self):
        # Create an initial expense
        expense = Expense.objects.create(
            user=self.user,
            amount=100.00,
            category=self.category,
            description="Lunch",
            recipient="Restaurant",
        )

        # Balance should be updated to reflect the initial expense (simulation, since we bypassed view)
        self.balance.current_amount -= expense.amount
        self.balance.save()

        url = reverse("edit_expense", args=[expense.id])
        data = {
            "amount": "150.00",
            "category": self.category.id,
            "description": "Lunch updated",
            "recipient": "Restaurant",
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # Redirect to expense_history

        # Verify expense was updated
        expense.refresh_from_db()
        self.assertEqual(expense.amount, 150.00)
        self.assertEqual(expense.description, "Lunch updated")

        # Verify balance was updated (-100 + 100 - 150) -> 850
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 850.00)

    def test_add_income_updates_balance(self):
        url = reverse("add_income")
        data = {
            "amount": "500.00",
            "category": self.income_category.id,
            "description": "Bonus",
            "source": "Company",
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        # Verify income was created
        self.assertEqual(Income.objects.filter(user=self.user).count(), 1)

        # Verify balance was updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1500.00)

    def test_edit_income_updates_balance(self):
        # Create initial income
        income = Income.objects.create(
            user=self.user,
            amount=500.00,
            category=self.income_category,
            description="Bonus",
            source="Company",
        )

        # Adjust balance to simulate income addition
        self.balance.current_amount += income.amount
        self.balance.save()

        url = reverse("edit_income", args=[income.id])
        data = {
            "amount": "600.00",
            "category": self.income_category.id,
            "description": "Bonus updated",
            "source": "Company",
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # Redirect to income history

        # Verify income was updated
        income.refresh_from_db()
        self.assertEqual(income.amount, 600.00)
        self.assertEqual(income.description, "Bonus updated")

        # Verify balance was updated (+500 - 500 + 600) -> 1600
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1600.00)
