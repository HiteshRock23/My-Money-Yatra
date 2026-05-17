from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from expenses.models import Balance, Expense, Category


class ExpensesLogicTests(TestCase):
    def setUp(self):
        """Setup."""
        # Create user
        self.user = get_user_model().objects.create_user(
            username="testuser", password="testpassword123"
        )

        # Create balance
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal("1000.00"),
            current_amount=Decimal("1000.00"),
        )

        # Create category
        self.category = Category.objects.create(
            user=self.user, name="Test Category", description="Test description"
        )

    def test_add_expense_reduces_balance(self):
        """Test add expense reduces balance."""
        self.client.login(username="testuser", password="testpassword123")
        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "100.00",
                "category": self.category.id,
                "description": "Test expense",
            },
        )

        self.assertEqual(response.status_code, 302)  # Redirect to dashboard
        self.assertEqual(Expense.objects.count(), 1)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("900.00"))

    def test_add_expense_insufficient_balance(self):
        """Test add expense insufficient balance."""
        self.client.login(username="testuser", password="testpassword123")
        response = self.client.post(
            reverse("add_expense"),
            {
                "amount": "1500.00",
                "category": self.category.id,
                "description": "Expensive item",
            },
        )

        self.assertEqual(
            response.status_code, 200
        )  # Should render the form again with message
        self.assertEqual(Expense.objects.count(), 0)  # Should not create expense

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))

    def test_delete_expense_refunds_balance(self):
        """Test delete expense refunds balance."""
        # First add an expense manually
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("100.00"),
            category=self.category,
            description="Test delete",
        )
        # Manually reduce balance as if expense was added normally
        self.balance.current_amount -= Decimal("100.00")
        self.balance.save()

        self.client.login(username="testuser", password="testpassword123")
        response = self.client.post(reverse("delete_expense", args=[expense.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Expense.objects.count(), 0)

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))
