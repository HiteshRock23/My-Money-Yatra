from django.test import TestCase
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Balance, Category, Expense

User = get_user_model()

class ExpenseTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.client.login(username='testuser', password='password')

        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

        self.category = Category.objects.create(
            user=self.user,
            name='Groceries',
            description='Test category'
        )

    def test_add_expense_updates_balance(self):
        url = reverse('add_expense')
        data = {
            'amount': '150.00',
            'category': self.category.id,
            'description': 'Test expense',
            'recipient': 'Supermarket'
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302) # Redirects to dashboard

        # Verify expense is created
        self.assertEqual(Expense.objects.count(), 1)
        expense = Expense.objects.first()
        self.assertEqual(expense.amount, Decimal('150.00'))

        # Verify balance is updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('850.00'))

    def test_delete_expense_restores_balance(self):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('200.00'),
            category=self.category,
            description='To delete'
        )

        self.balance.current_amount = self.balance.current_amount - expense.amount
        self.balance.save()
        self.assertEqual(self.balance.current_amount, Decimal('800.00'))

        url = reverse('delete_expense', args=[expense.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)

        # Verify expense is deleted
        self.assertEqual(Expense.objects.count(), 0)

        # Verify balance is restored
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1000.00'))
