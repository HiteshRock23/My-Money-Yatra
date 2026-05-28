from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from decimal import Decimal
from .models import (
    Balance,
    Category,
    Expense,
    IncomeCategory,
    Income,
    SavingsGoal,
    GoalContribution,
)

User = get_user_model()


class ExpenseIncomeTransactionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.client.login(username="testuser", password="testpassword")

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("1000.00"),
            current_amount=Decimal("1000.00"),
        )

        self.expense_category = Category.objects.create(
            user=self.user, name="Food", description="Groceries and dining"
        )

        self.income_category = IncomeCategory.objects.create(
            user=self.user, name="Salary", description="Monthly salary"
        )

        self.savings_goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal("500.00"),
            current_amount=Decimal("0.00"),
            end_date="2025-12-31",
        )

    def test_add_expense_reduces_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = Decimal("150.00")

        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": expense_amount,
                "category": self.expense_category.id,
                "description": "Groceries",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - expense_amount)
        self.assertTrue(Expense.objects.filter(amount=expense_amount).exists())

    def test_add_expense_insufficient_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = Decimal("1500.00")  # Greater than 1000.00

        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": expense_amount,
                "category": self.expense_category.id,
                "description": "Laptop",
            },
        )

        self.assertEqual(response.status_code, 200)  # Form re-renders with messages

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance)
        self.assertFalse(Expense.objects.filter(amount=expense_amount).exists())

    def test_add_income_increases_balance(self):
        initial_balance = self.balance.current_amount
        income_amount = Decimal("200.00")

        response = self.client.post(
            reverse("add_income"),
            {
                "amount": income_amount,
                "category": self.income_category.id,
                "description": "Bonus",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + income_amount)
        self.assertTrue(Income.objects.filter(amount=income_amount).exists())

    def test_goal_contribution_updates_goal(self):
        contribution_amount = Decimal("100.00")

        contribution = GoalContribution(
            user=self.user,
            goal=self.savings_goal,
            amount=contribution_amount,
            description="First saving",
        )
        contribution.save()

        self.savings_goal.refresh_from_db()
        self.assertEqual(self.savings_goal.current_amount, contribution_amount)
        self.assertFalse(self.savings_goal.achieved)

        # Test achievement trigger
        second_contribution = GoalContribution(
            user=self.user,
            goal=self.savings_goal,
            amount=Decimal("400.00"),
            description="Goal met",
        )
        second_contribution.save()

        self.savings_goal.refresh_from_db()
        self.assertEqual(self.savings_goal.current_amount, Decimal("500.00"))
        self.assertTrue(self.savings_goal.achieved)
