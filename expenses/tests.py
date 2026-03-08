from django.test import TestCase
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Expense, Category, Balance

class ModelTests(TestCase):
    def setUp(self):
        # Create a user
        self.user = User.objects.create_user(username='testuser', password='testpassword')

        # Create a category
        self.category = Category.objects.create(
            user=self.user,
            name='Food',
            description='Food expenses'
        )

        # Create a balance
        self.balance = Balance.objects.create(
            user=self.user,
            initial_amount=Decimal('1000.00'),
            current_amount=Decimal('1000.00')
        )

    def test_category_creation(self):
        """Test creating a category."""
        category = Category.objects.get(id=self.category.id)
        self.assertEqual(category.name, 'Food')
        self.assertEqual(category.user, self.user)
        self.assertEqual(str(category), 'Food')

    def test_balance_creation(self):
        """Test creating a balance."""
        balance = Balance.objects.get(id=self.balance.id)
        self.assertEqual(balance.initial_amount, Decimal('1000.00'))
        self.assertEqual(balance.current_amount, Decimal('1000.00'))
        self.assertEqual(balance.user, self.user)
        self.assertTrue(str(balance).startswith("testuser's Balance - "))

    def test_expense_creation(self):
        """Test creating an expense."""
        expense = Expense.objects.create(
            user=self.user,
            amount=Decimal('50.00'),
            category=self.category,
            description='Lunch',
            recipient='Restaurant'
        )
        self.assertEqual(expense.amount, Decimal('50.00'))
        self.assertEqual(expense.category, self.category)
        self.assertEqual(expense.user, self.user)
        self.assertTrue('testuser' in str(expense))
        self.assertTrue('50.00' in str(expense))

    def test_expense_does_not_automatically_deduct_balance_in_model(self):
        """
        Verify that creating an expense does not automatically update balance at the model level.
        The business logic for balance deduction is in the views, which is tested separately.
        """
        Expense.objects.create(
            user=self.user,
            amount=Decimal('50.00'),
            category=self.category,
            description='Lunch',
            recipient='Restaurant'
        )

        # Refresh balance from db
        balance = Balance.objects.get(id=self.balance.id)

        # Model save shouldn't affect balance by itself
        self.assertEqual(balance.current_amount, Decimal('1000.00'))
