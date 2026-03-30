from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Balance, Expense, Category, Income, IncomeCategory

class ConcurrencyAndBalanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

        self.expense_category = Category.objects.create(
            user=self.user,
            name='Test Expense Category',
            description='Test'
        )

        self.income_category = IncomeCategory.objects.create(
            user=self.user,
            name='Test Income Category',
            description='Test'
        )

    def test_add_expense_updates_balance(self):
        # Initial balance is 1000.00
        response = self.client.post(reverse('add_expense'), {
            'amount': '100.50',
            'category': self.expense_category.id,
            'description': 'Lunch',
            'recipient': 'Restaurant'
        })

        # After adding 100.50 expense, balance should be 899.50
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('899.50'))
        self.assertEqual(Expense.objects.count(), 1)
        self.assertEqual(response.status_code, 302) # Redirects on success

    def test_add_income_updates_balance(self):
        # Initial balance is 1000.00
        response = self.client.post(reverse('add_income'), {
            'amount': '250.25',
            'category': self.income_category.id,
            'description': 'Freelance',
            'source': 'Client'
        })

        # After adding 250.25 income, balance should be 1250.25
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1250.25'))
        self.assertEqual(Income.objects.count(), 1)
        self.assertEqual(response.status_code, 302) # Redirects on success

    def test_add_expense_insufficient_balance(self):
        # Initial balance is 1000.00
        response = self.client.post(reverse('add_expense'), {
            'amount': '1500.00', # Greater than balance
            'category': self.expense_category.id,
            'description': 'Laptop',
            'recipient': 'Store'
        })

        # Balance should remain 1000.00, no expense added
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1000.00'))
        self.assertEqual(Expense.objects.count(), 0)

        # Context should contain error message (if rendered, but it redirects on success,
        # but fails and re-renders form on insufficient balance)
        self.assertEqual(response.status_code, 200) # Form rendered again
