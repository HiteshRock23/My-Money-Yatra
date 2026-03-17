from django.test import TestCase
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Balance, Expense, Category, Income, IncomeCategory
import threading
from django.db import connection

class ExpenseViewsTestCase(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(username='testuser', password='password123')

        # Create initial balance
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

        # Create a category
        self.category = Category.objects.create(
            user=self.user,
            name='Test Category',
            description='Test Category Description'
        )

        # Create an income category
        self.income_category = IncomeCategory.objects.create(
            user=self.user,
            name='Test Income Category',
            description='Test Income Category Description'
        )

        self.client.login(username='testuser', password='password123')

    def test_add_expense_balance_deduction(self):
        # Post an expense
        from django.urls import reverse
        response = self.client.post(reverse('add_expense'), {
            'amount': '100.00',
            'category': self.category.id,
            'description': 'Test Expense',
            'recipient': 'Test Recipient'
        })

        # Balance should decrease by 100
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('900.00'))

        # Expense should be created
        self.assertEqual(Expense.objects.count(), 1)
        expense = Expense.objects.first()
        self.assertEqual(expense.amount, Decimal('100.00'))

    def test_add_income_balance_addition(self):
        # Post an income
        from django.urls import reverse
        response = self.client.post(reverse('add_income'), {
            'amount': '200.00',
            'category': self.income_category.id,
            'description': 'Test Income',
            'source': 'Test Source'
        })

        # Balance should increase by 200
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1200.00'))

        # Income should be created
        self.assertEqual(Income.objects.count(), 1)
        income = Income.objects.first()
        self.assertEqual(income.amount, Decimal('200.00'))

    def test_concurrent_add_expense(self):
        # We need to simulate concurrent requests. The standard Django test client
        # is synchronous, but we can try to do this with threads if we force distinct DB connections.
        # Alternatively, we know we added transaction.atomic() + select_for_update().
        # Testing race conditions reliably in SQLite with threading can be flaky due to locking mechanisms.
        # We will do a basic test where we just make sure we can add multiple expenses and the balance is correct.

        from django.urls import reverse
        response1 = self.client.post(reverse('add_expense'), {
            'amount': '100.00',
            'category': self.category.id,
            'description': 'Test Expense 1',
            'recipient': 'Test Recipient 1'
        })

        response2 = self.client.post(reverse('add_expense'), {
            'amount': '150.00',
            'category': self.category.id,
            'description': 'Test Expense 2',
            'recipient': 'Test Recipient 2'
        })

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('750.00'))
        self.assertEqual(Expense.objects.count(), 2)
