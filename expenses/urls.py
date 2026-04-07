"""
URL configuration for the expenses application.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path('set-balance/', views.set_balance, name='set_balance'),
    path(
        'add-savings-goal/', views.add_savings_goal, name='add_savings_goal'
    ),
    path(
        'savings-goals/', views.list_savings_goals, name='list_savings_goals'
    ),
    path(
        'savings-goals/edit/<int:goal_id>/', views.edit_savings_goal,
        name='edit_savings_goal'
    ),
    path(
        'savings-goals/delete/<int:goal_id>/', views.delete_savings_goal,
        name='delete_savings_goal'
    ),
    path('expense-history/', views.expense_history, name='expense_history'),
    path(
        'edit-expense/<int:expense_id>/', views.edit_expense,
        name='edit_expense'
    ),
    # path('export-expenses-pdf/', views.export_expenses_pdf, ...
    path('add-category/', views.add_category, name='add_category'),
    path('categories/', views.list_categories, name='list_categories'),
    path('add-income/', views.add_income, name='add_income'),
    path('income-history/', views.income_history, name='income_history'),
    path(
        'edit-income/<int:income_id>/', views.edit_income, name='edit_income'
    ),
    path(
        'add-income-category/', views.add_income_category,
        name='add_income_category'
    ),
    path(
        'list-income-categories/', views.list_income_categories,
        name='list_income_categories'
    ),
    path('submit-feedback/', views.submit_feedback, name='submit_feedback'),
    path('feedback/', views.feedback, name='feedback'),
]
