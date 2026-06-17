from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from decimal import Decimal
from .models import (
    Expense,
    Category,
    SavingsGoal,
    Balance,
    GoalContribution,
)

User = get_user_model()


class ExpenseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.category = Category.objects.create(user=self.user, name="Food")
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("100.00"),
            current_amount=Decimal("100.00"),
        )

    def test_expense_creation(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("20.50"),
            category=self.category,
            description="Lunch",
        )
        self.assertEqual(expense.amount, Decimal("20.50"))
        self.assertEqual(expense.user, self.user)
        self.assertEqual(expense.category, self.category)


class GoalContributionModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal("500.00"),
            current_amount=Decimal("0.00"),
            end_date="2025-12-31",
        )

    def test_goal_contribution_updates_goal_amount(self):
        # Create a contribution
        contribution = GoalContribution.objects.create(
            user=self.user, goal=self.goal, amount=Decimal("50.00")
        )

        # Refresh goal from db
        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("50.00"))
        self.assertFalse(self.goal.achieved)

    def test_goal_contribution_achieves_goal(self):
        contribution = GoalContribution.objects.create(
            user=self.user, goal=self.goal, amount=Decimal("500.00")
        )
        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("500.00"))
        self.assertTrue(self.goal.achieved)


class ViewsTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.client.login(username="testuser", password="testpassword")
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("100.00"),
            current_amount=Decimal("100.00"),
        )

    def test_add_expense_updates_balance(self):
        category = Category.objects.create(user=self.user, name="Utilities")
        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "30.00",
                "category": category.id,
                "description": "Internet",
                "recipient": "ISP",
            },
        )
        self.assertEqual(response.status_code, 302)  # Redirects to dashboard
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("70.00"))

    def test_add_expense_insufficient_balance(self):
        category = Category.objects.create(user=self.user, name="Utilities")
        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "150.00",  # more than 100
                "category": category.id,
                "description": "Internet",
                "recipient": "ISP",
            },
        )
        self.assertEqual(response.status_code, 200)  # Renders the page again with error
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("100.00"))  # Unchanged
