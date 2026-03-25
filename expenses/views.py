from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse, JsonResponse
from django.db import transaction
from django.template.loader import render_to_string
# from weasyprint import HTML  # Temporarily commented out due to missing dependencies
from datetime import datetime, timedelta, date
import json # Import the json module
from .models import Expense, SavingsGoal, Balance, Category, Achievement, IncomeCategory, Income, GoalContribution
from .forms import ExpenseForm, SavingsGoalForm, BalanceForm, CategoryForm, UserRegistrationForm, IncomeCategoryForm, IncomeForm, GoalContributionForm, FeedbackForm
from django.contrib.auth.forms import UserChangeForm, PasswordChangeForm, AuthenticationForm
from django.contrib.auth import update_session_auth_hash, authenticate, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.urls import reverse_lazy

@login_required
def dashboard(request):
    user = request.user
    balance = Balance.objects.filter(user=user).first()
    expenses = Expense.objects.filter(user=user).order_by('-date')[:5]
    goals = SavingsGoal.objects.filter(user=user, achieved=False)
    achievements = Achievement.objects.filter(user=user).order_by('-date_achieved')[:3]
    
    # Calculate monthly expenses
    today = datetime.now()
    first_day = today.replace(day=1)
    monthly_expenses = Expense.objects.filter(
        user=user,
        date__gte=first_day
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Calculate monthly income
    monthly_income = Income.objects.filter(
        user=user,
        date__gte=first_day
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    context = {
        'balance': balance,
        'expenses': expenses,
        'goals': goals,
        'achievements': achievements,
        'monthly_expenses': monthly_expenses,
        'monthly_income': monthly_income,
    }
    return render(request, 'expenses/dashboard.html', context)

@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                expense = form.save(commit=False)
                expense.user = request.user
                balance = Balance.objects.select_for_update().filter(user=request.user).first()
                if not balance:
                    messages.error(request, 'Please set your initial balance first!')
                    return redirect('set_balance')
                if balance.current_amount >= expense.amount:
                    balance.current_amount -= expense.amount
                    balance.save()
                    expense.save()
                    messages.success(request, 'Expense added successfully!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Insufficient balance!')
    else:
        # Only show categories for this user
        form = ExpenseForm()
        form.fields['category'].queryset = Category.objects.filter(user=request.user)
        if not Category.objects.filter(user=request.user).exists():
            messages.warning(request, 'Please add some expense categories first!')
            return redirect('add_category')
    return render(request, 'expenses/add_expense.html', {'form': form})

@login_required
def set_balance(request):
    if request.method == 'POST':
        form = BalanceForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                balance = form.save(commit=False)
                balance.user = request.user
                balance.current_amount = balance.initial_amount
                balance.save()
                messages.success(request, 'Initial balance set successfully!')
                return redirect('dashboard')
    else:
        form = BalanceForm()
    
    return render(request, 'expenses/set_balance.html', {'form': form})

@login_required
def add_savings_goal(request):
    if request.method == 'POST':
        form = SavingsGoalForm(request.POST, request.FILES)
        if form.is_valid():
            with transaction.atomic():
                goal = form.save(commit=False)
                goal.user = request.user
                goal.save()
                messages.success(request, 'Savings goal set successfully!')
                return redirect('dashboard')
    else:
        form = SavingsGoalForm()
    
    return render(request, 'expenses/add_savings_goal.html', {'form': form})

@login_required
def expense_history(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    total_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0

    # Prepare data for Category Distribution Pie Chart
    expenses_by_category = Expense.objects.filter(user=request.user).values('category__name').annotate(total_amount=Sum('amount')).order_by('-total_amount')

    category_labels = [item['category__name'] for item in expenses_by_category]
    category_data = [float(item['total_amount']) for item in expenses_by_category]
    
    context = {
        'expenses': expenses,
        'total_amount': total_amount,
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
    }
    return render(request, 'expenses/expense_history.html', context)

@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category added successfully!')
            return redirect('dashboard')
    else:
        form = CategoryForm()
    return render(request, 'expenses/add_category.html', {'form': form})

@login_required
def list_categories(request):
    categories = Category.objects.filter(user=request.user).order_by('name')
    return render(request, 'expenses/list_categories.html', {'categories': categories})

@login_required
def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                income = form.save(commit=False)
                income.user = request.user
                
                balance = Balance.objects.select_for_update().filter(user=request.user).first()
                if not balance:
                    messages.error(request, 'Please set your initial balance first!')
                    return redirect('set_balance')

                balance.current_amount += income.amount
                balance.save()
                income.save()
                messages.success(request, 'Income added successfully!')
                return redirect('dashboard')
    else:
        form = IncomeForm()
        form.fields['category'].queryset = IncomeCategory.objects.filter(user=request.user)
        if not IncomeCategory.objects.filter(user=request.user).exists():
            messages.warning(request, 'Please add some income categories first!')
            return redirect('add_income_category')
    return render(request, 'expenses/add_income.html', {'form': form})

@login_required
def income_history(request):
    incomes = Income.objects.filter(user=request.user).order_by('-date')
    total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0

    # Prepare data for Income Category Distribution Pie Chart
    income_by_category = Income.objects.filter(user=request.user).values('category__name').annotate(total_amount=Sum('amount')).order_by('-total_amount')

    income_category_labels = [item['category__name'] for item in income_by_category]
    income_category_data = [float(item['total_amount']) for item in income_by_category]
    
    context = {
        'incomes': incomes,
        'total_income': total_income,
        'income_category_labels': json.dumps(income_category_labels),
        'income_category_data': json.dumps(income_category_data),
    }
    return render(request, 'expenses/income_history.html', context)

@login_required
def add_income_category(request):
    if request.method == 'POST':
        form = IncomeCategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Income category added successfully!')
            return redirect('dashboard')
    else:
        form = IncomeCategoryForm()
    return render(request, 'expenses/add_income_category.html', {'form': form})

@login_required
def list_income_categories(request):
    categories = IncomeCategory.objects.filter(user=request.user).order_by('name')
    return render(request, 'expenses/list_income_categories.html', {'categories': categories})

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully! Please set your initial balance to start your journey.')
            
            # Create default expense categories for this user
            default_expense_categories = [
                ('Housing & Rent', 'Monthly house rent, EMI, maintenance charges, property tax'),
                ('Food & Groceries', 'Supermarket groceries, vegetables, fruits, dairy, eating out, food delivery'),
                ('Transportation', 'Fuel, public transport, cab services, vehicle maintenance, parking'),
                ('Utilities', 'Electricity, water, gas, internet, mobile bills, TV subscription'),
                ('Health & Medical', 'Doctor visits, medicines, health insurance, diagnostic tests'),
                ('Education', 'School/college fees, tuition, stationery, books'),
                ('Clothing & Personal Care', 'Clothes, shoes, salon/grooming, toiletries, cosmetics'),
                ('Social & Festive Expenses', 'Gifts, festivals, family functions, weddings'),
                ('Savings & Investments', 'SIPs, FDs, RDs, gold/silver, emergency fund'),
                ('Entertainment & Subscriptions', 'OTT platforms, movies, outings, subscriptions'),
                ('Loans & EMIs', 'Home loan, personal loan, credit card bill, EMIs'),
                ('Fitness & Wellness', 'Gym/yoga memberships, sports equipment, wellness apps')
            ]
            for name, description in default_expense_categories:
                Category.objects.create(user=user, name=name, description=description)

            # Create default income categories for this user
            default_income_categories = [
                ('Salary', 'Regular income from full-time or part-time jobs'),
                ('Business Income', 'Profits from shops, self-employment, services'),
                ('Freelancing / Gigs', 'Side jobs from freelancing platforms or personal networks'),
                ('Internship / Stipend', 'Income during industrial training or paid internships'),
                ('Tuition / Coaching', 'Earnings from teaching, tutoring, online courses'),
                ('Product Selling / Resale', 'Selling goods online/offline (OLX, Meesho, Flipkart, etc.)'),
                ('Cashback & Rewards', 'Money received from digital payments, credit cards, shopping apps'),
                ('Gifts / Festival Money', 'Money from family/friends during festivals, birthdays, events'),
                ('Bank Interest / FD / RD', 'Interest earned from savings accounts, fixed or recurring deposits'),
                ('Investments', 'Profits from stocks, mutual funds, crypto, P2P lending'),
                ('Rental Income', 'Monthly rent from house, shop, office space'),
                ('Pension / Schemes', 'Income from pensions or government aid (PM-Kisan, old age schemes)'),
            ]
            for name, description in default_income_categories:
                IncomeCategory.objects.create(user=user, name=name, description=description)

            from django.contrib.auth import login
            login(request, user)
            return redirect('set_balance')
    else:
        form = UserRegistrationForm()
    return render(request, 'expenses/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('dashboard')
    else:
        form = AuthenticationForm()
    
    return render(request, 'expenses/login.html', {'form': form})

@login_required
def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)
        if form.is_valid():
            with transaction.atomic():
                new_expense = form.save(commit=False)
                old_expense_amount = Expense.objects.get(id=expense_id).amount
                balance = Balance.objects.select_for_update().filter(user=request.user).first()
                if balance:
                    balance.current_amount += old_expense_amount  # Add back the old amount
                    if balance.current_amount >= new_expense.amount:
                        balance.current_amount -= new_expense.amount  # Subtract new amount
                        balance.save()
                        new_expense.save()
                        messages.success(request, 'Expense updated successfully!')
                        return redirect('expense_history')
                    else:
                        messages.error(request, 'Insufficient balance to update expense!')
                else:
                    new_expense.save()
                    messages.success(request, 'Expense updated successfully!')
                    return redirect('expense_history')
    else:
        form = ExpenseForm(instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)
    return render(request, 'expenses/edit_expense_inline.html', {'form': form, 'expense': expense})

@login_required
def edit_income(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        form.fields['category'].queryset = IncomeCategory.objects.filter(user=request.user)
        if form.is_valid():
            with transaction.atomic():
                new_income = form.save(commit=False)
                # Update balance if amount changed
                old_income_amount = Income.objects.get(id=income_id).amount
                balance = Balance.objects.select_for_update().filter(user=request.user).first()
                if balance:
                    balance.current_amount -= old_income_amount  # Subtract old amount
                    balance.current_amount += new_income.amount     # Add new amount
                    balance.save()
                new_income.save()
                messages.success(request, 'Income updated successfully!')
                return redirect('income_history')
    else:
        form = IncomeForm(instance=income)
        form.fields['category'].queryset = IncomeCategory.objects.filter(user=request.user)
    return render(request, 'expenses/edit_income_inline.html', {'form': form, 'income': income})

@login_required
def list_savings_goals(request):
    goals = SavingsGoal.objects.filter(user=request.user).order_by('-end_date')

    context = {
        'goals': goals,
    }
    return render(request, 'expenses/list_savings_goals.html', context)

@login_required
def edit_savings_goal(request, goal_id):
    goal = get_object_or_404(SavingsGoal, id=goal_id, user=request.user)
    if request.method == 'POST':
        form = SavingsGoalForm(request.POST, request.FILES, instance=goal)
        if form.is_valid():
            with transaction.atomic():
                locked_goal = SavingsGoal.objects.select_for_update().get(id=goal_id, user=request.user)
                # Form.save(commit=False) modifies the instance bound to the form, but we need
                # to apply those changes to the locked instance to avoid race conditions
                # and still save form data correctly. However, a simpler way is to update the
                # locked instance fields directly if we need to modify current_amount

                amount_to_add = form.cleaned_data.get('amount_to_add')
                if amount_to_add and amount_to_add > 0:
                    remaining = locked_goal.target_amount - locked_goal.current_amount
                    if amount_to_add > remaining:
                        amount_to_add = remaining
                        messages.warning(request, f'You can only add up to the remaining amount (₹{remaining}) to reach your goal.')
                    if amount_to_add > 0:
                        locked_goal.current_amount = locked_goal.current_amount + amount_to_add
                        if locked_goal.current_amount >= locked_goal.target_amount and not locked_goal.achieved:
                            locked_goal.achieved = True
                            # Check if completed within target date
                            if locked_goal.end_date >= date.today():
                                Achievement.objects.create(
                                    user=request.user,
                                    goal=locked_goal,
                                    medal_type="Goal Achiever"
                                )
                                messages.success(request, f'Congratulations! You achieved your goal: {locked_goal.title}! One step closer to financial stability.')
                            else:
                                messages.info(request, f'You achieved your goal: {locked_goal.title}, but after the target date.')
                        messages.success(request, f'Successfully added {amount_to_add} to {locked_goal.title}!')
                    else:
                        messages.warning(request, 'Goal already reached. No more money can be added.')

                # Now we must save the form, but we should make sure we're saving the form's changes
                # onto the locked instance or simply save the form, since the form is bound to 'goal'
                # which is the same row. But to be safe with locking, we save the locked_goal first,
                # then we can save the form (which updates other fields)
                locked_goal.save()

                # Update the other fields from the form
                goal_to_save = form.save(commit=False)
                goal_to_save.current_amount = locked_goal.current_amount
                goal_to_save.achieved = locked_goal.achieved
                goal_to_save.save()

                return redirect('list_savings_goals')
    else:
        form = SavingsGoalForm(instance=goal)
    context = {
        'form': form,
        'goal': goal
    }
    return render(request, 'expenses/edit_savings_goal.html', context)

@login_required
def delete_savings_goal(request, goal_id):
    goal = get_object_or_404(SavingsGoal, id=goal_id, user=request.user)
    if request.method == 'POST': # Ensure it's a POST request for deletion
        with transaction.atomic():
            locked_goal = SavingsGoal.objects.select_for_update().get(id=goal_id, user=request.user)
            locked_goal.delete()
            messages.success(request, 'Savings goal deleted successfully!')
            return redirect('list_savings_goals')
    # If it's a GET request, just redirect to list goals or show a confirmation page
    return redirect('list_savings_goals')

def terms_and_conditions(request):
    return render(request, 'expenses/terms_and_conditions.html')

@login_required
def delete_expense(request, expense_id):
    if request.method == 'POST':
        with transaction.atomic():
            expense = get_object_or_404(Expense, id=expense_id, user=request.user)
            # Update balance before deleting expense
            balance = Balance.objects.select_for_update().filter(user=request.user).first()
            if balance:
                balance.current_amount += expense.amount # Add the amount back to balance
                balance.save()
            expense.delete()
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'fail', 'message': 'Invalid request method'}, status=400)

@login_required
def delete_income(request, income_id):
    if request.method == 'POST':
        with transaction.atomic():
            income = get_object_or_404(Income, id=income_id, user=request.user)
            # Update balance before deleting income
            balance = Balance.objects.select_for_update().filter(user=request.user).first()
            if balance:
                balance.current_amount -= income.amount # Subtract the amount from balance
                balance.save()
            income.delete()
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'fail', 'message': 'Invalid request method'}, status=400)

def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            return JsonResponse({'success': True})
        return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)

def feedback(request):
    thank_you = False
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            thank_you = True
    else:
        form = FeedbackForm()
    return render(request, 'expenses/feedback.html', {'form': form, 'thank_you': thank_you})

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'expenses/landing.html')
