from django.test import TestCase
from django.contrib.auth import get_user_model
from expenses.models import Expense, Balance, SavingsGoal, GoalContribution, Category

class ExpensesTests(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.user = self.User.objects.create_user(username="testuser", password="password")

    def test_expense_creation(self):
        category = Category.objects.create(user=self.user, name="Food")
        expense = Expense.objects.create(user=self.user, amount=100.50, category=category, description="Lunch")
        self.assertEqual(Expense.objects.count(), 1)
        self.assertEqual(expense.amount, 100.50)
        self.assertEqual(expense.description, "Lunch")

    def test_balance_creation(self):
        balance = Balance.objects.create(user=self.user, initial_amount=500.00, current_amount=500.00)
        self.assertEqual(Balance.objects.count(), 1)
        self.assertEqual(balance.initial_amount, 500.00)

    def test_goal_contribution_updates_goal(self):
        from decimal import Decimal
        goal = SavingsGoal.objects.create(user=self.user, title="Vacation", target_amount=Decimal('1000.00'), current_amount=Decimal('0.00'), end_date="2026-01-01")
        contribution = GoalContribution.objects.create(user=self.user, goal=goal, amount=Decimal('250.00'))

        # Refresh goal from db
        goal.refresh_from_db()
        self.assertEqual(goal.current_amount, Decimal('250.00'))
        self.assertFalse(goal.achieved)

        # Complete the goal
        contribution2 = GoalContribution.objects.create(user=self.user, goal=goal, amount=Decimal('750.00'))
        goal.refresh_from_db()
        self.assertEqual(goal.current_amount, Decimal('1000.00'))
        self.assertTrue(goal.achieved)
