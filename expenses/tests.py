from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from expenses.models import Balance, Expense, Category, Income, IncomeCategory

User = get_user_model()


class TestAddExpense(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser", password="password123"
        )
        self.client.login(username="testuser", password="password123")
        self.category = Category.objects.create(user=self.user, name="Food")

    def test_add_expense_sufficient_balance(self):
        Balance.objects.create(
            user=self.user, initial_amount=100.00, current_amount=100.00
        )

        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "20.00",
                "category": self.category.id,
                "description": "Lunch",
            },
        )

        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        balance = Balance.objects.get(user=self.user)
        self.assertEqual(balance.current_amount, 80.00)
        self.assertEqual(Expense.objects.count(), 1)

    def test_add_expense_insufficient_balance(self):
        Balance.objects.create(
            user=self.user, initial_amount=10.00, current_amount=10.00
        )

        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "20.00",
                "category": self.category.id,
                "description": "Lunch",
            },
        )

        self.assertEqual(response.status_code, 200)  # Render form with error

        balance = Balance.objects.get(user=self.user)
        self.assertEqual(balance.current_amount, 10.00)  # Balance unchanged
        self.assertEqual(Expense.objects.count(), 0)  # Expense not created


class TestAddIncome(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser", password="password123"
        )
        self.client.login(username="testuser", password="password123")
        self.category = IncomeCategory.objects.create(user=self.user, name="Salary")

    def test_add_income(self):
        Balance.objects.create(
            user=self.user, initial_amount=100.00, current_amount=100.00
        )

        response = self.client.post(
            reverse("add_income"),
            {
                "amount": "50.00",
                "category": self.category.id,
                "description": "Bonus",
            },
        )

        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        balance = Balance.objects.get(user=self.user)
        self.assertEqual(balance.current_amount, 150.00)
        self.assertEqual(Income.objects.count(), 1)
