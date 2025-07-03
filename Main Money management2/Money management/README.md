# Money Management Web Application

A simple and user-friendly web application to help users track their expenses, set savings goals, and manage their finances effectively.

## Features

1. Expense Tracking
   - Add expenses with details (amount, purpose, date)
   - Track remaining balance
   - Record payment recipients

2. Historical Records
   - Monthly expense history
   - Graphical representation of expenses
   - Comparison between different time periods

3. Savings Goals
   - Set monthly savings targets
   - Earn virtual medals for achieving goals
   - Track progress towards goals

4. Detailed Records
   - Record payment recipients
   - Track payment dates and times
   - Maintain comprehensive expense history

5. Balance Management
   - Set initial balance
   - Automatic balance updates
   - Notifications for exceeding limits

6. Data Analysis
   - Compare expenses across different time periods
   - Generate reports and insights
   - Export data in PDF format

## Setup Instructions

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- Windows:
```bash
venv\Scripts\activate
```
- Unix/MacOS:
```bash
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

7. Visit http://127.0.0.1:8000/ in your web browser

## Note
This application is for tracking and managing expenses only. It does not handle actual money transactions. 