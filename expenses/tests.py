from django.test import TestCase
from django.contrib.auth import get_user_model
from expenses.models import Category, Expense
from decimal import Decimal

class CategoryModelTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.category = Category.objects.create(
            user=self.user,
            name='Groceries',
            description='Monthly grocery expenses'
        )

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Groceries')
        self.assertEqual(self.category.user.username, 'testuser')
        self.assertEqual(str(self.category), 'Groceries')

class ExpenseModelTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.category = Category.objects.create(
            user=self.user,
            name='Utilities',
            description='Monthly utility bills'
        )
        self.expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('150.00'),
            category=self.category,
            description='Electric Bill'
        )

    def test_expense_creation(self):
        self.assertEqual(self.expense.amount, Decimal('150.00'))
        self.assertEqual(self.expense.category.name, 'Utilities')
        self.assertEqual(self.expense.user.username, 'testuser')
        self.assertIn('testuser - 150.00', str(self.expense))
