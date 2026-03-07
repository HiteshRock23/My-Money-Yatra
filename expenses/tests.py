from django.test import TestCase
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Expense, Category, Balance

class ExpenseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.category = Category.objects.create(user=self.user, name='Groceries', description='Food items')
        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal('1000.00'), current_amount=Decimal('1000.00'))

    def test_expense_creation(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('50.00'),
            category=self.category,
            description='Weekly groceries',
            recipient='Supermarket'
        )
        self.assertEqual(expense.amount, Decimal('50.00'))
        self.assertEqual(expense.user, self.user)
        self.assertEqual(expense.category, self.category)
        self.assertEqual(str(expense), f"{self.user.username} - {expense.amount} - {expense.date.strftime('%Y-%m-%d')}")

    def test_category_assignment(self):
        self.assertEqual(self.category.name, 'Groceries')
        self.assertEqual(self.category.user, self.user)
        self.assertEqual(str(self.category), 'Groceries')

    def test_balance_update(self):
        expense_amount = Decimal('50.00')
        self.balance.current_amount -= expense_amount
        self.balance.save()
        self.assertEqual(self.balance.current_amount, Decimal('950.00'))
        self.assertEqual(str(self.balance), f"{self.user.username}'s Balance - {self.balance.current_amount}")
