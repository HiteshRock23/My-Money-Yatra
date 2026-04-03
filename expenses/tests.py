from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Expense, Income, Balance, Category, IncomeCategory
from decimal import Decimal

class BalanceOperationsTestCase(TestCase):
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
            name='Food',
            description='Food and Groceries'
        )

        self.income_category = IncomeCategory.objects.create(
            user=self.user,
            name='Salary',
            description='Monthly Salary'
        )

    def test_add_expense_reduces_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = Decimal('100.00')

        response = self.client.post(reverse('add_expense'), {
            'amount': str(expense_amount),
            'category': self.expense_category.id,
            'description': 'Lunch',
            'recipient': 'Restaurant'
        })

        self.assertEqual(response.status_code, 302)  # Redirects on success

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - expense_amount)
        self.assertEqual(Expense.objects.count(), 1)

    def test_add_expense_insufficient_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = Decimal('1500.00')  # More than 1000

        response = self.client.post(reverse('add_expense'), {
            'amount': str(expense_amount),
            'category': self.expense_category.id,
            'description': 'TV',
            'recipient': 'Store'
        })

        # Should stay on the same page with an error, not redirecting to dashboard
        # Let's check that balance did not change
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance)
        self.assertEqual(Expense.objects.count(), 0)

    def test_add_income_increases_balance(self):
        initial_balance = self.balance.current_amount
        income_amount = Decimal('500.00')

        response = self.client.post(reverse('add_income'), {
            'amount': str(income_amount),
            'category': self.income_category.id,
            'description': 'Bonus',
            'source': 'Company'
        })

        self.assertEqual(response.status_code, 302)  # Redirects on success

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + income_amount)
        self.assertEqual(Income.objects.count(), 1)

    def test_edit_income_updates_balance_correctly(self):
        # First add an income
        income = Income.objects.create(
            user=self.user,
            amount=Decimal('200.00'),
            category=self.income_category,
            description='Old Income',
            source='Old Source'
        )
        self.balance.current_amount += Decimal('200.00')
        self.balance.save()

        initial_balance = self.balance.current_amount # Now 1200
        new_income_amount = Decimal('300.00') # Changed amount

        response = self.client.post(reverse('edit_income', args=[income.id]), {
            'amount': str(new_income_amount),
            'category': self.income_category.id,
            'description': 'Updated Income',
            'source': 'Old Source'
        })

        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        # Should subtract 200 and add 300
        self.assertEqual(self.balance.current_amount, initial_balance - Decimal('200.00') + new_income_amount)

    def test_edit_expense_updates_balance_correctly(self):
        # First add an expense
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('100.00'),
            category=self.expense_category,
            description='Old Expense',
            recipient='Old Recipient'
        )
        self.balance.current_amount -= Decimal('100.00')
        self.balance.save()

        initial_balance = self.balance.current_amount # Now 900
        new_expense_amount = Decimal('250.00') # Changed amount

        response = self.client.post(reverse('edit_expense', args=[expense.id]), {
            'amount': str(new_expense_amount),
            'category': self.expense_category.id,
            'description': 'Updated Expense',
            'recipient': 'Old Recipient'
        })

        self.assertEqual(response.status_code, 302)

        self.balance.refresh_from_db()
        # Should add 100 and subtract 250
        self.assertEqual(self.balance.current_amount, initial_balance + Decimal('100.00') - new_expense_amount)

    def test_delete_expense_restores_balance(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('150.00'),
            category=self.expense_category,
            description='Books',
            recipient='Bookstore'
        )
        self.balance.current_amount -= Decimal('150.00')
        self.balance.save()

        initial_balance = self.balance.current_amount # Now 850

        response = self.client.post(reverse('delete_expense', args=[expense.id]))
        self.assertEqual(response.status_code, 200) # Returns JSONResponse

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + Decimal('150.00'))
        self.assertEqual(Expense.objects.count(), 0)

    def test_delete_income_reduces_balance(self):
        income = Income.objects.create(
            user=self.user,
            amount=Decimal('250.00'),
            category=self.income_category,
            description='Gift',
            source='Friend'
        )
        self.balance.current_amount += Decimal('250.00')
        self.balance.save()

        initial_balance = self.balance.current_amount # Now 1250

        response = self.client.post(reverse('delete_income', args=[income.id]))
        self.assertEqual(response.status_code, 200) # Returns JSONResponse

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - Decimal('250.00'))
        self.assertEqual(Income.objects.count(), 0)
