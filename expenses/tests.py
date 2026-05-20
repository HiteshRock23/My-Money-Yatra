"""Test cases for the expenses application."""

from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from expenses.models import Balance, Expense, Category

User = get_user_model()


class BalanceModelTest(TestCase):
    """Test cases for the Balance model."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.balance = Balance.objects.create(
            user=self.user, initial_amount=Decimal("1000.00"), current_amount=Decimal("1000.00")
        )

    def test_balance_creation(self):
        """Test creating a balance instance."""
        self.assertEqual(self.balance.initial_amount, Decimal("1000.00"))
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))
        self.assertEqual(
            str(self.balance), f"{self.user.username}'s Balance - {self.balance.current_amount}"
        )


class ExpenseModelTest(TestCase):
    """Test cases for the Expense model."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.category = Category.objects.create(
            user=self.user, name="Groceries", description="Monthly groceries"
        )
        self.expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("50.00"),
            category=self.category,
            description="Bought milk and bread",
            recipient="Supermarket",
        )

    def test_expense_creation(self):
        """Test creating an expense instance."""
        self.assertEqual(self.expense.amount, Decimal("50.00"))
        self.assertEqual(self.expense.category.name, "Groceries")
        self.assertTrue("testuser - 50.00" in str(self.expense))


class ViewTest(TestCase):
    """Test cases for the views in the expenses application."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.client.login(username="testuser", password="testpassword")

        self.category = Category.objects.create(
            user=self.user, name="Groceries", description="Monthly groceries"
        )
        self.balance = Balance.objects.create(
            user=self.user, initial_amount=Decimal("1000.00"), current_amount=Decimal("1000.00")
        )

    def test_dashboard_view(self):
        """Test the dashboard view renders correctly."""
        response = self.client.get("/expenses/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "expenses/dashboard.html")

    def test_add_expense_updates_balance(self):
        """Test adding an expense updates the balance correctly."""
        response = self.client.post(
            "/expenses/add-expense/",
            {
                "amount": "50.00",
                "category": self.category.id,
                "description": "Test expense",
            },
        )
        self.assertEqual(response.status_code, 302)  # Should redirect to dashboard

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("950.00"))
