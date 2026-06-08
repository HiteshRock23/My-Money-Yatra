from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from decimal import Decimal
from unittest.mock import patch
from .models import Expense, Income, Balance, Category, IncomeCategory, SavingsGoal, GoalContribution

User = get_user_model()


class FinancialAtomicityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testuser", password="testpassword")
        self.client.login(username="testuser", password="testpassword")

        self.balance = Balance.objects.create(user=self.user, initial_amount=Decimal("1000.00"), current_amount=Decimal("1000.00"))

        self.expense_category = Category.objects.create(user=self.user, name="Food")
        self.income_category = IncomeCategory.objects.create(user=self.user, name="Salary")

        self.savings_goal = SavingsGoal.objects.create(
            user=self.user,
            title="Vacation",
            target_amount=Decimal("5000.00"),
            current_amount=Decimal("0.00"),
            end_date="2025-12-31"
        )

    @patch('expenses.models.Expense.save', side_effect=Exception("Database error"))
    def test_add_expense_atomicity(self, mock_save):
        data = {
            "amount": "100.00",
            "category": self.expense_category.id,
            "description": "Lunch"
        }
        with self.assertRaises(Exception):
            self.client.post(reverse("add_expense"), data)

        # Verify that balance was NOT updated because the transaction should have rolled back
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))

    @patch('expenses.models.Income.save', side_effect=Exception("Database error"))
    def test_add_income_atomicity(self, mock_save):
        data = {
            "amount": "500.00",
            "category": self.income_category.id,
            "description": "Bonus"
        }
        with self.assertRaises(Exception):
            self.client.post(reverse("add_income"), data)

        # Verify that balance was NOT updated
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1000.00"))

    def test_edit_income_atomicity(self):
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("200.00"),
            category=self.income_category,
            description="Initial Income"
        )
        self.balance.current_amount += Decimal("200.00")
        self.balance.save()

        data = {
            "amount": "300.00",
            "category": self.income_category.id,
            "description": "Updated Income"
        }

        with patch('expenses.models.Income.save', side_effect=Exception("Database error")):
            with self.assertRaises(Exception):
                self.client.post(reverse("edit_income", args=[income.id]), data)

        # Verify that balance and income were NOT updated
        self.balance.refresh_from_db()
        income.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1200.00"))
        self.assertEqual(income.amount, Decimal("200.00"))

    @patch('expenses.models.Expense.delete', side_effect=Exception("Database error"))
    def test_delete_expense_atomicity(self, mock_delete):
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal("50.00"),
            category=self.expense_category,
            description="Coffee"
        )
        self.balance.current_amount -= Decimal("50.00")
        self.balance.save()

        with self.assertRaises(Exception):
            self.client.post(reverse("delete_expense", args=[expense.id]))

        # Verify that balance was NOT restored (rolled back) and expense still exists
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("950.00"))
        self.assertTrue(Expense.objects.filter(id=expense.id).exists())

    @patch('expenses.models.Income.delete', side_effect=Exception("Database error"))
    def test_delete_income_atomicity(self, mock_delete):
        income = Income.objects.create(
            user=self.user,
            amount=Decimal("150.00"),
            category=self.income_category,
            description="Gift"
        )
        self.balance.current_amount += Decimal("150.00")
        self.balance.save()

        with self.assertRaises(Exception):
            self.client.post(reverse("delete_income", args=[income.id]))

        # Verify that balance was NOT updated (rolled back) and income still exists
        self.balance.refresh_from_db()
        self.assertEqual(self.balance.current_amount, Decimal("1150.00"))
        self.assertTrue(Income.objects.filter(id=income.id).exists())

    @patch('django.db.models.Model.save', side_effect=Exception("Database error"))
    def test_goal_contribution_save_atomicity(self, mock_save):
        contribution = GoalContribution(
            user=self.user,
            goal=self.savings_goal,
            amount=Decimal("100.00"),
            description="First contribution"
        )

        with self.assertRaises(Exception):
            contribution.save()

        # Verify goal amount was NOT updated
        self.savings_goal.refresh_from_db()
        self.assertEqual(self.savings_goal.current_amount, Decimal("0.00"))
