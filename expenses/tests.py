from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Balance, Expense, Category

class ExpenseBalanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.client.login(username='testuser', password='password123')
        self.balance = Balance.objects.create(user=self.user, initial_amount=1000.00, current_amount=1000.00)
        self.category = Category.objects.create(user=self.user, name='Food', description='Food expenses')

    def test_add_expense_deducts_balance(self):
        response = self.client.post(reverse('add_expense'), {
            'amount': '100.00',
            'category': self.category.id,
            'description': 'Lunch',
            'recipient': 'Restaurant'
        })
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 900.00)

    def test_delete_expense_refunds_balance(self):
        expense = Expense.objects.create(user=self.user, amount=100.00, category=self.category, description='Lunch')
        self.balance.current_amount -= 100.00
        self.balance.save()

        response = self.client.post(reverse('delete_expense', args=[expense.id]))
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1000.00)

    def test_edit_expense_adjusts_balance(self):
        expense = Expense.objects.create(user=self.user, amount=100.00, category=self.category, description='Lunch')
        self.balance.current_amount -= 100.00
        self.balance.save()

        response = self.client.post(reverse('edit_expense', args=[expense.id]), {
            'amount': '150.00',
            'category': self.category.id,
            'description': 'Lunch Update',
            'recipient': 'Restaurant'
        })
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 850.00)

from .models import IncomeCategory, Income

class IncomeBalanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser2', password='password123')
        self.client.login(username='testuser2', password='password123')
        self.balance = Balance.objects.create(user=self.user, initial_amount=1000.00, current_amount=1000.00)
        self.category = IncomeCategory.objects.create(user=self.user, name='Salary', description='Monthly salary')

    def test_add_income_adds_to_balance(self):
        response = self.client.post(reverse('add_income'), {
            'amount': '500.00',
            'category': self.category.id,
            'description': 'Bonus',
            'source': 'Company'
        })
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1500.00)

    def test_delete_income_deducts_from_balance(self):
        income = Income.objects.create(user=self.user, amount=500.00, category=self.category, description='Bonus')
        self.balance.current_amount += 500.00
        self.balance.save()

        response = self.client.post(reverse('delete_income', args=[income.id]))
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1000.00)

    def test_edit_income_adjusts_balance(self):
        income = Income.objects.create(user=self.user, amount=500.00, category=self.category, description='Bonus')
        self.balance.current_amount += 500.00
        self.balance.save()

        response = self.client.post(reverse('edit_income', args=[income.id]), {
            'amount': '600.00',
            'category': self.category.id,
            'description': 'Bonus Update',
            'source': 'Company'
        })
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 1600.00)

from .models import SavingsGoal
import datetime

class SavingsGoalTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser3', password='password123')
        self.client.login(username='testuser3', password='password123')
        self.balance = Balance.objects.create(user=self.user, initial_amount=1000.00, current_amount=1000.00)
        self.goal = SavingsGoal.objects.create(
            user=self.user,
            title='Vacation',
            target_amount=500.00,
            current_amount=0.00,
            end_date=datetime.date.today() + datetime.timedelta(days=30),
            priority='HIGH'
        )

    def test_add_money_to_goal_deducts_balance(self):
        response = self.client.post(reverse('edit_savings_goal', args=[self.goal.id]), {
            'title': 'Vacation',
            'target_amount': '500.00',
            'end_date': (datetime.date.today() + datetime.timedelta(days=30)).strftime('%Y-%m-%d'),
            'priority': 'HIGH',
            'amount_to_add': '200.00'
        })
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, 800.00)

        self.goal.refresh_from_db()
        self.assertEqual(self.goal.current_amount, 200.00)

