"""
Unit tests for the expenses application.
"""
from decimal import Decimal
from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Balance, Expense, Category, SavingsGoal

User = get_user_model()

class BalanceTransactionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')
        self.balance = Balance.objects.create(
            user=self.user, initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )
        self.category = Category.objects.create(
            user=self.user, name="Food", description="Food expenses"
        )

    def test_add_expense_deducts_balance(self):
        url = reverse('add_expense')
        data = {
            'amount': '200.00',
            'category': self.category.id,
            'description': 'Lunch',
            'recipient': 'Restaurant'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302) # Redirect to dashboard

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('800.00'))
        self.assertEqual(Expense.objects.count(), 1)

    def test_add_expense_insufficient_balance(self):
        url = reverse('add_expense')
        data = {
            'amount': '1200.00',
            'category': self.category.id,
            'description': 'Expensive Item',
            'recipient': 'Store'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200) # Re-render form with error

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1000.00'))
        self.assertEqual(Expense.objects.count(), 0)

    def test_edit_savings_goal_concurrency(self):
        goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal('500.00'),
            current_amount=Decimal('100.00'),
            end_date=date.today()
        )
        url = reverse('edit_savings_goal', args=[goal.id])
        data = {
            'title': "Vacation",
            'target_amount': '500.00',
            'end_date': date.today().strftime('%Y-%m-%d'),
            'priority': 'MEDIUM',
            'amount_to_add': '50.00'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)

        goal.refresh_from_db()
        self.assertEqual(goal.current_amount, Decimal('150.00'))
