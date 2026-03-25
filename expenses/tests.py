from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Balance, Expense, Income, Category, IncomeCategory

class ExpenseIncomeBalanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        # Set up categories
        self.expense_category = Category.objects.create(user=self.user, name='Food', description='Food expenses')
        self.income_category = IncomeCategory.objects.create(user=self.user, name='Salary', description='Monthly salary')

        # Set initial balance
        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal('1000.00'), current_amount=Decimal('1000.00'))

    def test_add_expense_updates_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = Decimal('100.00')

        response = self.client.post(reverse('add_expense'), {
            'amount': expense_amount,
            'category': self.expense_category.id,
            'description': 'Lunch',
        })

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - expense_amount)
        self.assertEqual(Expense.objects.count(), 1)
        self.assertEqual(response.status_code, 302) # Redirects to dashboard

    def test_add_income_updates_balance(self):
        initial_balance = self.balance.current_amount
        income_amount = Decimal('500.00')

        response = self.client.post(reverse('add_income'), {
            'amount': income_amount,
            'category': self.income_category.id,
            'description': 'Bonus',
        })

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + income_amount)
        self.assertEqual(Income.objects.count(), 1)
        self.assertEqual(response.status_code, 302) # Redirects to dashboard

    def test_edit_expense_updates_balance(self):
        # First add an expense
        expense = Expense.objects.create(
            user=self.user, amount=Decimal('200.00'), category=self.expense_category, description='Dinner'
        )
        self.balance.current_amount -= expense.amount
        self.balance.save()

        initial_balance = self.balance.current_amount
        new_expense_amount = Decimal('150.00')

        response = self.client.post(reverse('edit_expense', args=[expense.id]), {
            'amount': new_expense_amount,
            'category': self.expense_category.id,
            'description': 'Dinner modified',
        })

        self.balance.refresh_from_db()
        # Old amount (200) was refunded, new amount (150) deducted -> net change +50
        expected_balance = initial_balance + expense.amount - new_expense_amount
        self.assertEqual(self.balance.current_amount, expected_balance)
        self.assertEqual(response.status_code, 302)

    def test_delete_expense_updates_balance(self):
        expense = Expense.objects.create(
            user=self.user, amount=Decimal('300.00'), category=self.expense_category, description='Groceries'
        )
        self.balance.current_amount -= expense.amount
        self.balance.save()

        initial_balance = self.balance.current_amount

        response = self.client.post(reverse('delete_expense', args=[expense.id]))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + expense.amount)
        self.assertEqual(Expense.objects.count(), 0)
        self.assertEqual(response.status_code, 200)

    def test_delete_income_updates_balance(self):
        income = Income.objects.create(
            user=self.user, amount=Decimal('400.00'), category=self.income_category, description='Side gig'
        )
        self.balance.current_amount += income.amount
        self.balance.save()

        initial_balance = self.balance.current_amount

        response = self.client.post(reverse('delete_income', args=[income.id]))

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - income.amount)
        self.assertEqual(Income.objects.count(), 0)
        self.assertEqual(response.status_code, 200)

