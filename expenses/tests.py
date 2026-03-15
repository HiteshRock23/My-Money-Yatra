from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Balance, Category, IncomeCategory, Expense, Income

class TransactionTests(TestCase):
    def setUp(self):
        # Set up a test user
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client = Client()
        self.client.login(username='testuser', password='testpassword')

        # Set up initial balance
        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal('1000.00'), current_amount=Decimal('1000.00'))

        # Set up categories
        self.expense_category = Category.objects.create(user=self.user, name='Food', description='Food expenses')
        self.income_category = IncomeCategory.objects.create(user=self.user, name='Salary', description='Monthly salary')

    def test_add_expense_balance_update(self):
        """Test that adding an expense correctly deducts from the user's balance."""
        expense_data = {
            'amount': '200.00',
            'category': self.expense_category.id,
            'description': 'Groceries',
            'recipient': 'Supermarket'
        }

        # Add the expense via POST request
        response = self.client.post(reverse('add_expense'), expense_data)

        # Check that it redirected successfully (e.g., to the dashboard)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

        # Verify the expense was created
        self.assertEqual(Expense.objects.count(), 1)

        # Verify the balance was updated (1000 - 200 = 800)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('800.00'))

    def test_add_income_balance_update(self):
        """Test that adding an income correctly adds to the user's balance."""
        income_data = {
            'amount': '500.00',
            'category': self.income_category.id,
            'description': 'Freelance work',
            'source': 'Client A'
        }

        # Add the income via POST request
        response = self.client.post(reverse('add_income'), income_data)

        # Check that it redirected successfully
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

        # Verify the income was created
        self.assertEqual(Income.objects.count(), 1)

        # Verify the balance was updated (1000 + 500 = 1500)
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1500.00'))
