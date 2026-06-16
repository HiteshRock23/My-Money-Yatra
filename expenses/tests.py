from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from expenses.models import (
    Balance,
    Category,
    Expense,
    IncomeCategory,
    Income,
    SavingsGoal,
)
from decimal import Decimal

User = get_user_model()


class TransactionBalanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.client.login(username="testuser", password="testpassword")

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("1000.00"),
            current_amount=Decimal("1000.00"),
        )

        self.expense_category = Category.objects.create(user=self.user, name="Food")
        self.income_category = IncomeCategory.objects.create(
            user=self.user, name="Salary"
        )

        self.goal = SavingsGoal.objects.create(
            user=self.user,
            title="Car",
            target_amount=Decimal("5000.00"),
            current_amount=Decimal("0.00"),
            end_date="2025-12-31",
        )

    def test_add_expense_updates_balance(self):
        url = reverse("add_expense")
        data = {
            "amount": "100.00",
            "category": self.expense_category.id,
            "description": "Lunch",
            "recipient": "Restaurant",
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("dashboard"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("900.00"))
        self.assertEqual(Expense.objects.count(), 1)

    def test_edit_expense_updates_balance(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            category=self.expense_category,
            description="Lunch",
        )
        self.balance.current_amount -= Decimal("100.00")
        self.balance.save()

        url = reverse("edit_expense", args=[expense.id])
        data = {
            "amount": "150.00",
            "category": self.expense_category.id,
            "description": "Big Lunch",
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("expense_history"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("850.00"))
        expense.refresh_from_db()
        self.assertEqual(expense.amount, Decimal("150.00"))

    def test_delete_expense_updates_balance(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            category=self.expense_category,
            description="Lunch",
        )
        self.balance.current_amount -= Decimal("100.00")
        self.balance.save()

        url = reverse("delete_expense", args=[expense.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))
        self.assertEqual(Expense.objects.count(), 0)

    def test_add_income_updates_balance(self):
        url = reverse("add_income")
        data = {
            "amount": "500.00",
            "category": self.income_category.id,
            "description": "Bonus",
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("dashboard"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1500.00"))
        self.assertEqual(Income.objects.count(), 1)

    def test_edit_income_updates_balance(self):
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("500.00"),
            category=self.income_category,
            description="Bonus",
        )
        self.balance.current_amount += Decimal("500.00")
        self.balance.save()

        url = reverse("edit_income", args=[income.id])
        data = {
            "amount": "600.00",
            "category": self.income_category.id,
            "description": "Big Bonus",
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("income_history"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1600.00"))
        income.refresh_from_db()
        self.assertEqual(income.amount, Decimal("600.00"))

    def test_delete_income_updates_balance(self):
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("500.00"),
            category=self.income_category,
            description="Bonus",
        )
        self.balance.current_amount += Decimal("500.00")
        self.balance.save()

        url = reverse("delete_income", args=[income.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))
        self.assertEqual(Income.objects.count(), 0)

    def test_edit_savings_goal_deducts_balance(self):
        url = reverse("edit_savings_goal", args=[self.goal.id])
        data = {
            "title": "Car",
            "target_amount": "5000.00",
            "end_date": "2025-12-31",
            "priority": "MEDIUM",
            "amount_to_add": "200.00",
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("list_savings_goals"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("800.00"))

        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("200.00"))

    def test_edit_savings_goal_insufficient_funds(self):
        url = reverse("edit_savings_goal", args=[self.goal.id])
        data = {
            "title": "Car",
            "target_amount": "5000.00",
            "end_date": "2025-12-31",
            "priority": "MEDIUM",
            "amount_to_add": "1200.00",  # Greater than initial balance 1000
        }
        response = self.client.post(url, data)
        self.assertRedirects(response, reverse("list_savings_goals"))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))

        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("0.00"))
