from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from decimal import Decimal
from .models import Balance, Expense, Category, Income, IncomeCategory

User = get_user_model()

class ExpenseTrackerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')

        self.category = Category.objects.create(user=self.user, name='Food', description='Food expenses')
        self.income_category = IncomeCategory.objects.create(user=self.user, name='Salary', description='Monthly salary')

        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal('1000.00'), current_amount=Decimal('1000.00'))

    def test_add_expense_success(self):
        response = self.client.post(reverse('add_expense'), {
            'amount': '200.00',
            'category': self.category.id,
            'description': 'Lunch',
            'recipient': 'Restaurant'
        })
        self.assertEqual(response.status_code, 302)

        # Verify balance dropped
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('800.00'))

        # Verify expense created
        self.assertTrue(Expense.objects.filter(amount=Decimal('200.00'), description='Lunch').exists())

    def test_add_expense_insufficient_funds(self):
        response = self.client.post(reverse('add_expense'), {
            'amount': '1200.00',
            'category': self.category.id,
            'description': 'Expensive Item',
            'recipient': 'Store'
        })

        # Balance should not change
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1000.00'))

        # Expense should not be created
        self.assertFalse(Expense.objects.filter(amount=Decimal('1200.00')).exists())

    def test_add_income(self):
        response = self.client.post(reverse('add_income'), {
            'amount': '500.00',
            'category': self.income_category.id,
            'description': 'Bonus',
            'source': 'Company'
        })
        self.assertEqual(response.status_code, 302)

        # Verify balance increased
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1500.00'))

        # Verify income created
        self.assertTrue(Income.objects.filter(amount=Decimal('500.00')).exists())
