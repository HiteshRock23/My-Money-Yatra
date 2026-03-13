from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Balance, Category, IncomeCategory, Expense, Income
from decimal import Decimal

class TransactionTests(TestCase):
    def setUp(self):
        # Create user
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        # Create balance
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

        # Create categories
        self.expense_category = Category.objects.create(
            user=self.user,
            name='Test Expense Category'
        )
        self.income_category = IncomeCategory.objects.create(
            user=self.user,
            name='Test Income Category'
        )

    def test_add_expense_updates_balance(self):
        """Test adding an expense correctly deducts from balance."""
        initial_balance = self.balance.current_amount
        expense_amount = Decimal('150.00')

        response = self.client.post(reverse('add_expense'), {
            'amount': expense_amount,
            'category': self.expense_category.id,
            'description': 'Test expense',
            'recipient': 'Test store'
        })

        self.assertRedirects(response, reverse('dashboard'))

        # Verify balance updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - expense_amount)

        # Verify expense created
        self.assertEqual(Expense.objects.count(), 1)
        self.assertEqual(Expense.objects.first().amount, expense_amount)

    def test_add_expense_insufficient_balance(self):
        """Test adding an expense greater than current balance fails gracefully."""
        initial_balance = self.balance.current_amount
        expense_amount = Decimal('2000.00') # Greater than 1000

        response = self.client.post(reverse('add_expense'), {
            'amount': expense_amount,
            'category': self.expense_category.id,
            'description': 'Expensive item',
            'recipient': 'Luxury store'
        })

        # The view re-renders the form with an error message (handled via messages framework, but view just re-renders or redirects depending on implementation. In current implementation, it re-renders form with error in messages)
        # Check current implementation: it re-renders 'expenses/add_expense.html'
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'expenses/add_expense.html')

        # Verify balance NOT updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance)

        # Verify expense NOT created
        self.assertEqual(Expense.objects.count(), 0)

    def test_add_income_updates_balance(self):
        """Test adding income correctly adds to balance."""
        initial_balance = self.balance.current_amount
        income_amount = Decimal('500.00')

        response = self.client.post(reverse('add_income'), {
            'amount': income_amount,
            'category': self.income_category.id,
            'description': 'Test income',
            'source': 'Side hustle'
        })

        self.assertRedirects(response, reverse('dashboard'))

        # Verify balance updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + income_amount)

        # Verify income created
        self.assertEqual(Income.objects.count(), 1)
        self.assertEqual(Income.objects.first().amount, income_amount)

    def test_delete_expense_updates_balance(self):
        """Test deleting an expense refunds the balance."""
        # Create an expense directly
        expense_amount = Decimal('100.00')
        expense = Expense.objects.create(
            user=self.user,
            amount=expense_amount,
            category=self.expense_category,
            description='To be deleted'
        )

        # Deduct from balance directly to simulate correct starting state
        self.balance.current_amount -= expense_amount
        self.balance.save()
        initial_balance = self.balance.current_amount

        # Delete expense via view
        response = self.client.post(reverse('delete_expense', args=[expense.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'success'})

        # Verify balance updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + expense_amount)

        # Verify expense deleted
        self.assertEqual(Expense.objects.count(), 0)
