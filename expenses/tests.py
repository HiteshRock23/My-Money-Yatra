"""
Unit tests for the expenses app.
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Balance, Category, Expense

User = get_user_model()

class ExpensesTestCase(TestCase):
    """Test case for expenses app."""

    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser', email='test@test.com', password='testpassword'
        )
        self.category = Category.objects.create(
            user=self.user, name='Food', description='Food expenses'
        )

    def test_login_and_dashboard(self):
        """Test user login and dashboard access."""
        login = self.client.login(username='testuser', password='testpassword')
        self.assertTrue(login)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'expenses/dashboard.html')

    def test_set_balance(self):
        """Test setting user balance."""
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(reverse('set_balance'), {
            'initial_amount': '1000.00'
        })
        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        balance = Balance.objects.get(user=self.user)
        self.assertEqual(balance.initial_amount, 1000.00)
        self.assertEqual(balance.current_amount, 1000.00)

    def test_add_expense(self):
        """Test adding an expense updates the balance."""
        self.client.login(username='testuser', password='testpassword')
        Balance.objects.create(user=self.user, initial_amount=1000.00, current_amount=1000.00)

        response = self.client.post(reverse('add_expense'), {
            'amount': '200.00',
            'category': self.category.id,
            'description': 'Lunch',
        })

        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        self.assertTrue(Expense.objects.filter(user=self.user, amount=200.00).exists())

        # Verify balance is updated
        balance = Balance.objects.get(user=self.user)
        self.assertEqual(balance.current_amount, 800.00)
