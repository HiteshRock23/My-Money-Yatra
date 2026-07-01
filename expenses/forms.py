"""
Form models for the expenses app.
"""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Balance, Category, Expense, Feedback, GoalContribution, Income, IncomeCategory, SavingsGoal

# from .models import Profile


class UserRegistrationForm(UserCreationForm):
    """UserRegistrationForm form."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)

    class Meta:
        model = get_user_model()
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


class ExpenseForm(forms.ModelForm):
    """ExpenseForm form."""

    class Meta:
        model = Expense
        fields = ["amount", "category", "description", "recipient"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "amount": forms.NumberInput(attrs={"step": "0.01"}),
            "category": forms.Select(attrs={"class": "form-select"}),
        }


class SavingsGoalForm(forms.ModelForm):
    """SavingsGoalForm form."""

    amount_to_add = forms.DecimalField(
        label="Add Money to Goal",
        max_digits=10,
        decimal_places=2,
        required=False,
        min_value=0.01,
        widget=forms.NumberInput(attrs={"step": "0.01", "class": "form-control"}),
    )

    class Meta:
        model = SavingsGoal
        fields = ["title", "target_amount", "start_date", "end_date", "priority", "picture", "why_it_matters"]
        widgets = {
            "target_amount": forms.NumberInput(attrs={"step": "0.01"}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "why_it_matters": forms.Textarea(attrs={"rows": 3}),
        }


class BalanceForm(forms.ModelForm):
    """BalanceForm form."""

    class Meta:
        model = Balance
        fields = ["initial_amount"]
        widgets = {
            "initial_amount": forms.NumberInput(attrs={"step": "0.01"}),
        }


class CategoryForm(forms.ModelForm):
    """CategoryForm form."""

    class Meta:
        model = Category
        fields = ["name", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class IncomeCategoryForm(forms.ModelForm):
    """IncomeCategoryForm form."""

    class Meta:
        model = IncomeCategory
        fields = ["name", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class IncomeForm(forms.ModelForm):
    """IncomeForm form."""

    class Meta:
        model = Income
        fields = ["amount", "category", "description", "source"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "amount": forms.NumberInput(attrs={"step": "0.01"}),
        }


class GoalContributionForm(forms.ModelForm):
    """GoalContributionForm form."""

    class Meta:
        model = GoalContribution
        fields = ["amount", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "amount": forms.NumberInput(attrs={"step": "0.01"}),
        }


class FeedbackForm(forms.ModelForm):
    """FeedbackForm form."""

    class Meta:
        model = Feedback
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 2, "placeholder": "Your feedback..."}),
        }


# class ProfileForm(forms.ModelForm):
#     class Meta:
#         model = Profile
#         fields = ['image']
