# Expense Tracker

A web-based expense tracking application built with Python, Flask and SQLite for a 5th-semester SEPM project.

## Features

- User registration, login and logout
- Add, edit and delete income and expense transactions
- View total income, expenses and available balance
- Set a monthly budget and track the remaining amount
- View category-wise and monthly expense summaries
- Store transaction and budget data per user

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, Jinja templates

## Project Structure

```text
ExpenseTracker/
├── app.py                 # Flask application and routes
├── database.py            # Database initialization
├── expense_tracker.db     # Local SQLite database
├── templates/             # HTML templates
└── static/
    └── css/               # Stylesheets
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kumarvelurahul-cmd/ExpenseTracker.git
cd ExpenseTracker
```

### 2. Create a virtual environment (optional)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install flask
```

### 4. Run the application

```bash
python app.py
```

Open the local address displayed in the terminal (usually http://127.0.0.1:5000). The application initializes the SQLite database on startup.

## How to Use

1. Sign up with a username, email and password.
2. Log in to access the dashboard.
3. Add income or expense transactions with a category and date.
4. Set a monthly budget and review your spending summaries.
5. Edit or delete transactions as needed.

## Database

The application uses SQLite tables for users, transactions and monthly budgets. The database is created or updated by `database.py` during application startup.

## Notes

This project is intended for educational and local development use. Avoid committing personal financial data or real user accounts to the repository. The development server is not intended for production deployment.

## Future Improvements

- Export transaction reports to CSV or PDF
- Add date-range filters and more visualizations
- Improve form validation and production deployment configuration

## Author

Developed by a team of 3 members as part of the 5th-semester Software Engineering and Project Management (SEPM) project.

Security

- User passwords are stored using password hashing.
- Login authentication protects access to the dashboard.
- Each user can access only their own transaction and budget records.
