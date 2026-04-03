from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from expenses.models import Balance, Expense, Category, Income, IncomeCategory, SavingsGoal
from decimal import Decimal
from datetime import date, timedelta

class ExpenseTransactionTests(TestCase):
    def setUp(self):
        # Create a user
        self.user = User.objects.create_user(username='testuser', password='testpassword')

        # Create categories
        self.expense_category = Category.objects.create(user=self.user, name='Food', description='Food expenses')
        self.income_category = IncomeCategory.objects.create(user=self.user, name='Salary', description='Monthly salary')

        # Create initial balance
        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal('1000.00'), current_amount=Decimal('1000.00'))

    def test_add_expense_updates_balance(self):
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(reverse('add_expense'), {
            'amount': '200.00',
            'category': self.expense_category.id,
            'description': 'Dinner',
            'recipient': 'Restaurant'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('800.00'))
        self.assertEqual(Expense.objects.count(), 1)

    def test_edit_expense_updates_balance(self):
        # Create an expense first
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('200.00'),
            category=self.expense_category,
            description='Dinner'
        )
        self.balance.current_amount -= expense.amount
        self.balance.save()

        self.client.login(username='testuser', password='testpassword')

        # Now edit the expense amount to 150 (which means 50 should be refunded)
        response = self.client.post(reverse('edit_expense', args=[expense.id]), {
            'amount': '150.00',
            'category': self.expense_category.id,
            'description': 'Dinner (edited)'
        })
        self.assertRedirects(response, reverse('expense_history'))
        self.balance.refresh_from_db()
        # Original: 1000 -> Added expense: 800 -> Edited expense to 150: 850
        self.assertEqual(self.balance.current_amount, Decimal('850.00'))

        expense.refresh_from_db()
        self.assertEqual(expense.amount, Decimal('150.00'))
        self.assertEqual(expense.description, 'Dinner (edited)')

    def test_add_income_updates_balance(self):
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(reverse('add_income'), {
            'amount': '500.00',
            'category': self.income_category.id,
            'description': 'Bonus',
            'source': 'Work'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal('1500.00'))
        self.assertEqual(Income.objects.count(), 1)

    def test_edit_savings_goal_deducts_balance(self):
        goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal('1000.00'),
            current_amount=Decimal('0.00'),
            end_date=date.today() + timedelta(days=30)
        )

        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(reverse('edit_savings_goal', args=[goal.id]), {
            'title': 'Vacation',
            'target_amount': '1000.00',
            'end_date': (date.today() + timedelta(days=30)).strftime('%Y-%m-%d'),
            'amount_to_add': '300.00',
            'priority': 'MEDIUM'
        })

        self.assertRedirects(response, reverse('list_savings_goals'))
        self.balance.refresh_from_db()
        goal.refresh_from_db()

        # Original balance: 1000 -> Goal deduction: 300 -> Remaining: 700
        self.assertEqual(self.balance.current_amount, Decimal('700.00'))
        self.assertEqual(goal.current_amount, Decimal('300.00'))
