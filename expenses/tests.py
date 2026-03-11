from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Balance, Expense, Income, Category, IncomeCategory

class BalanceTransactionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client.login(username='testuser', password='password123')

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

        self.expense_category = Category.objects.create(
            user=self.user,
            name='Food',
            description='Food expenses'
        )

        self.income_category = IncomeCategory.objects.create(
            user=self.user,
            name='Salary',
            description='Monthly salary'
        )

    def test_add_expense_reduces_balance(self):
        url = reverse('add_expense')
        data = {
            'amount': '100.00',
            'category': self.expense_category.id,
            'description': 'Lunch',
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('900.00'))
        self.assertEqual(Expense.objects.count(), 1)

    def test_add_income_increases_balance(self):
        url = reverse('add_income')
        data = {
            'amount': '500.00',
            'category': self.income_category.id,
            'description': 'Bonus',
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 302)  # Redirect to dashboard

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1500.00'))
        self.assertEqual(Income.objects.count(), 1)
