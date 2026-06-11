"""
Unit tests for the expenses application.
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from decimal import Decimal
from .models import Category, Expense, SavingsGoal, Balance, GoalContribution


class ExpenseModelTest(TestCase):
    """Test suite for the Expense model."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.category = Category.objects.create(user=self.user, name="Food")
        self.expense = Expense.objects.create(
            user=self.user,
            amount=50.00,
            category=self.category,
            description="Lunch",
        )

    def test_expense_creation(self):
        """Test that an expense is correctly created and string representation matches."""
        self.assertEqual(self.expense.amount, 50.00)
        self.assertTrue("testuser" in str(self.expense))
        self.assertTrue("50.0" in str(self.expense))


class BalanceModelTest(TestCase):
    """Test suite for the Balance model."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=1000.00,
            current_amount=1000.00,
        )

    def test_balance_creation(self):
        """Test that balance is correctly created."""
        self.assertEqual(self.balance.current_amount, 1000.00)
        self.assertTrue("testuser's Balance" in str(self.balance))


class GoalContributionTest(TestCase):
    """Test suite for GoalContribution signal/save behavior."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal("500.00"),
            current_amount=Decimal("0.00"),
            end_date="2025-12-31"
        )

    def test_goal_amount_updates_on_contribution(self):
        """Test that adding a contribution updates the goal's current amount."""
        GoalContribution.objects.create(
            user=self.user,
            goal=self.goal,
            amount=Decimal("100.00")
        )
        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("100.00"))
        self.assertFalse(self.goal.achieved)

        GoalContribution.objects.create(
            user=self.user,
            goal=self.goal,
            amount=Decimal("400.00")
        )
        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, Decimal("500.00"))
        self.assertTrue(self.goal.achieved)


class DashboardViewTest(TestCase):
    """Test suite for the Dashboard view."""

    def setUp(self):
        self.client = Client()
        self.user = get_user_model().objects.create_user(username="testuser", password="testpassword")
        self.url = reverse("dashboard")

    def test_dashboard_requires_login(self):
        """Test that an unauthenticated user is redirected to login."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("login")))

    def test_dashboard_authenticated(self):
        """Test that an authenticated user can access the dashboard."""
        self.client.login(username="testuser", password="testpassword")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "expenses/dashboard.html")
