from django.test import TestCase
from django.contrib.auth import get_user_model
from decimal import Decimal
from .models import Expense, Balance, Category

User = get_user_model()

class ExpenseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.category = Category.objects.create(user=self.user, name='Food', description='Groceries and dining')
        self.expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('15.50'),
            category=self.category,
            description='Lunch',
            recipient='Restaurant'
        )

    def test_expense_creation(self):
        self.assertEqual(self.expense.amount, Decimal('15.50'))
        self.assertEqual(self.expense.user, self.user)
        self.assertEqual(self.expense.category, self.category)
        self.assertEqual(self.expense.description, 'Lunch')
        self.assertEqual(self.expense.recipient, 'Restaurant')

class BalanceModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

    def test_balance_creation(self):
        self.assertEqual(self.balance.initial_amount, Decimal('1000.00'))
        self.assertEqual(self.balance.current_amount, Decimal('1000.00'))
        self.assertEqual(self.balance.user, self.user)
