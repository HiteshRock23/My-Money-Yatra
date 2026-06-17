# MY MONEY YATRA - Repository Condition Report

## Overview
This report outlines the current condition of the MY MONEY YATRA repository, covering testing, linting, formatting, and structural issues. It also suggests actionable improvements to make the codebase more robust, secure, and maintainable.

## 1. Testing and Code Coverage
- **Current Status:**
  - The repository has **0 unit tests**. Running `python manage.py test` executes 0 tests.
  - Overall code coverage (`coverage report`) is **50%**.
  - `expenses/views.py` has the lowest coverage at **19%**.
- **Recommendations:**
  - Implement comprehensive unit tests in `expenses/tests.py`.
  - Cover core models (`Expense`, `SavingsGoal`, `Balance`, `GoalContribution`), forms, and critical views.
  - Test boundary conditions and error handling, especially for financial calculations and balance updates.

## 2. Linting and Code Quality
- **Flake8 Status:**
  - Multiple `E302` (expected 2 blank lines, found 1), `W293` (blank line contains whitespace), and `E501` (line too long) issues.
  - Several unused imports (`F401`), particularly in `expenses/views.py` and `expenses/models.py`.
- **Pylint Status:**
  - rated at **6.22/10**.
  - Missing docstrings in modules, classes, and functions (`C0114`, `C0115`, `C0116`).
  - Wrong import orders (`C0411`).
  - User model imported directly from `django.contrib.auth.models` (`E5142`), which is not recommended.
- **Bandit (Security Linting):**
  - **No issues identified.** Security baseline is solid regarding standard Python security rules.
- **Recommendations:**
  - Remove all unused imports.
  - Add docstrings to all modules, models, classes, and views to improve maintainability and resolve PyLint warnings.
  - Follow the standard import order: standard library, third-party, and then local imports.

## 3. Code Formatting
- **Black Status:**
  - Running `black --check .` reveals that **14 files would be reformatted**.
- **Recommendations:**
  - Run `black .` to automatically format all Python code to adhere to PEP 8 standards, improving readability and consistency.

## 4. Structural and Architecture Improvements
- **User Model References:**
  - The `User` model is currently imported directly (`from django.contrib.auth.models import User`).
  - **Recommendation:** Update this to use `settings.AUTH_USER_MODEL` in `models.py` (for ForeignKeys) and `get_user_model()` from `django.contrib.auth` in forms and views to ensure forward compatibility with custom User models.
- **Concurrency and Transactions:**
  - Financial operations, such as adding expenses or contributing to savings goals, update multiple models or depend on current state (e.g., updating a user's `Balance` when an `Expense` is added or deleted).
  - **Recommendation:** These operations must be wrapped in `transaction.atomic()` blocks to prevent race conditions. The `select_for_update()` feature shouldn't be used since the database backend is SQLite.
- **Model Save Overrides:**
  - In `GoalContribution.save()`, the logic updates the `SavingsGoal.current_amount` and calls `self.goal.save()`. Wrapping this operation in an atomic transaction is highly recommended.
- **Form Usage:**
  - Ensure that when extracting data from forms or updating models through forms, `form.save(commit=False)` is used effectively before altering related models to preserve integrity and compatibility.

## Summary of Planned Changes
1. **Fix User model references:** Use `settings.AUTH_USER_MODEL` and `get_user_model()`.
2. **Implement Atomic Transactions:** Secure financial updates in `models.py` and `views.py`.
3. **Add Unit Tests:** Implement core test cases in `expenses/tests.py` to bump test execution from 0.
4. **Linting and Formatting:** Clean up unused imports, add missing docstrings, run `black` formatting, and add `.coverage` to `.gitignore`.
