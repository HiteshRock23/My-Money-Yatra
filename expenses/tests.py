from django.test import TestCase
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Category, Expense, Balance

class CategoryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.category = Category.objects.create(
            user=self.user,
            name='Test Category',
            description='Test Description'
        )

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Test Category')
        self.assertEqual(self.category.description, 'Test Description')
        self.assertEqual(self.category.user, self.user)

    def test_category_str(self):
        self.assertEqual(str(self.category), 'Test Category')


class ExpenseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.category = Category.objects.create(
            user=self.user,
            name='Test Category',
            description='Test Description'
        )
        self.expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('50.00'),
            category=self.category,
            description='Test Expense Description',
            recipient='Test Recipient'
        )

    def test_expense_creation(self):
        self.assertEqual(self.expense.amount, Decimal('50.00'))
        self.assertEqual(self.expense.category, self.category)
        self.assertEqual(self.expense.description, 'Test Expense Description')
        self.assertEqual(self.expense.recipient, 'Test Recipient')
        self.assertEqual(self.expense.user, self.user)

    def test_expense_str(self):
        expected_str = f"testuser - 50.00 - {self.expense.date.strftime('%Y-%m-%d')}"
        self.assertEqual(str(self.expense), expected_str)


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

    def test_balance_str(self):
        self.assertEqual(str(self.balance), "testuser's Balance - 1000.00")
