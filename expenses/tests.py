from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Balance, Expense, Category

class BalanceExpenseTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.login(username='testuser', password='testpassword')

        self.category = Category.objects.create(user=self.user, name="Test Category")
        self.balance = Balance.objects.create(user=self.user, initial_amount=1000.00, current_amount=1000.00)

    def test_add_expense_updates_balance(self):
        initial_balance = self.balance.current_amount
        expense_amount = 100.00

        response = self.client.post(reverse('add_expense'), {
            'amount': expense_amount,
            'category': self.category.id,
            'description': 'Test Expense',
        })

        self.assertEqual(response.status_code, 302)  # Should redirect on success
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance - expense_amount)

    def test_edit_expense_updates_balance(self):
        # Create initial expense
        expense_amount = 100.00
        expense = Expense.objects.create(
            user=self.user,
            amount=expense_amount,
            category=self.category,
            description="Initial"
        )
        # Manually update balance as view would
        self.balance.current_amount -= expense_amount
        self.balance.save()

        initial_balance = self.balance.current_amount

        # Edit expense to new amount
        new_expense_amount = 150.00
        response = self.client.post(reverse('edit_expense', args=[expense.id]), {
            'amount': new_expense_amount,
            'category': self.category.id,
            'description': 'Edited Expense',
        })

        self.assertEqual(response.status_code, 302)
        self.balance.refresh_from_db()
        # Initial balance was (1000 - 100) = 900.
        # Edit changes amount from 100 to 150. New balance should be 1000 - 150 = 850.
        # Or, current balance (900) + old (100) - new (150) = 850.
        self.assertEqual(self.balance.current_amount, initial_balance + expense_amount - new_expense_amount)

    def test_delete_expense_updates_balance(self):
        # Create initial expense
        expense_amount = 100.00
        expense = Expense.objects.create(
            user=self.user,
            amount=expense_amount,
            category=self.category,
            description="To Delete"
        )
        self.balance.current_amount -= expense_amount
        self.balance.save()

        initial_balance = self.balance.current_amount

        response = self.client.post(reverse('delete_expense', args=[expense.id]))

        self.assertEqual(response.status_code, 200) # Returns JSONResponse
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, initial_balance + expense_amount)
