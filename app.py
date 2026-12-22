from flask import Flask, render_template, request, redirect, jsonify, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date
from database import create_database

app = Flask(__name__)
app.secret_key = 'expense_tracker_secret_key'

create_database()
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect('expense_tracker.db')
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (username, email, password)
                VALUES (?, ?, ?)
            """, (username, email, hashed_password))
            user_id = cursor.lastrowid

            cursor.execute(
                "UPDATE transactions SET user_id = ? WHERE user_id IS NULL",
                (user_id,)
            )

            cursor.execute(
                "UPDATE budgets SET user_id = ? WHERE user_id IS NULL",
                (user_id,)
            )

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Email already registered!"

        conn.close()
        return redirect('/login')

    return render_template('signup.html')
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('expense_tracker.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        )

        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/')

        return "Invalid email or password!"

    return render_template('login.html')
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/')
def home():

    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']

    conn = sqlite3.connect('expense_tracker.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT SUM(amount) FROM transactions
        WHERE transaction_type = 'income'
        AND user_id = ?
    """, (user_id,))
    income = cursor.fetchone()[0] or 0

    cursor.execute("""
        SELECT SUM(amount) FROM transactions
        WHERE transaction_type = 'expense'
        AND user_id = ?
    """, (user_id,))
    expenses = cursor.fetchone()[0] or 0

    balance = income - expenses

    current_month = date.today().strftime('%Y-%m')

    cursor.execute(
        "SELECT amount FROM budgets WHERE month = ? AND user_id = ?",
        (current_month, user_id)
    )
    budget = cursor.fetchone()

    monthly_budget = budget[0] if budget else 0

    cursor.execute("""
        SELECT SUM(amount)
        FROM transactions
        WHERE transaction_type = 'expense'
        AND strftime('%Y-%m', transaction_date) = ?
        AND user_id = ?
    """, (current_month, user_id))

    current_month_expenses = cursor.fetchone()[0] or 0

    remaining_budget = monthly_budget - current_month_expenses

    cursor.execute("""
        SELECT * FROM transactions
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    transactions = cursor.fetchall()

    cursor.execute("""
        SELECT strftime('%Y-%m', transaction_date), SUM(amount)
        FROM transactions
        WHERE transaction_type = 'expense'
        AND user_id = ?
        GROUP BY strftime('%Y-%m', transaction_date)
        ORDER BY strftime('%Y-%m', transaction_date)
    """, (user_id,))

    monthly_expenses = cursor.fetchall()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE transaction_type = 'expense'
        AND user_id = ?
        GROUP BY category
    """, (user_id,))

    category_data = cursor.fetchall()

    conn.close()

    return render_template(
        'index.html',
        income=income,
        expenses=expenses,
        balance=balance,
        transactions=transactions,
        category_data=category_data,
        monthly_expenses=monthly_expenses,
        monthly_budget=monthly_budget,
        current_month_expenses=current_month_expenses,
        remaining_budget=remaining_budget
    )

@app.route('/set_budget', methods=['POST'])
def set_budget():

    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']
    amount = float(request.form['budget'])
    current_month = date.today().strftime('%Y-%m')

    conn = sqlite3.connect('expense_tracker.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM budgets WHERE month = ? AND user_id = ?",
        (current_month, user_id)
    )

    existing_budget = cursor.fetchone()

    if existing_budget:
        cursor.execute(
            "UPDATE budgets SET amount = ? WHERE month = ? AND user_id = ?",
            (amount, current_month, user_id)
        )
    else:
        cursor.execute(
            "INSERT INTO budgets (month, amount, user_id) VALUES (?, ?, ?)",
            (current_month, amount, user_id)
        )

    conn.commit()
    conn.close()

    return redirect('/')
    
@app.route('/add_transaction', methods=['GET', 'POST'])
def add_transaction():

    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        transaction_type = request.form['type']
        category = request.form['category']
        transaction_date = request.form['date']

        conn = sqlite3.connect('expense_tracker.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO transactions
            (title, amount, transaction_type, category, transaction_date, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, amount, transaction_type, category, transaction_date, user_id))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_transaction.html')
@app.route('/delete_transaction/<int:id>')
def delete_transaction(id):

    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']

    conn = sqlite3.connect('expense_tracker.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ? AND user_id = ?",
        (id, user_id)
    )

    conn.commit()
    conn.close()

    return redirect('/')
@app.route('/edit_transaction/<int:id>', methods=['GET', 'POST'])
def edit_transaction(id):

    if 'user_id' not in session:
        return redirect('/login')

    user_id = session['user_id']

    conn = sqlite3.connect('expense_tracker.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        title = request.form['title']
        amount = request.form['amount']
        transaction_type = request.form['type']
        category = request.form['category']
        transaction_date = request.form['date']

        cursor.execute("""
            UPDATE transactions
            SET title=?, amount=?, transaction_type=?,
                category=?, transaction_date=?
            WHERE id=? AND user_id=?
        """, (title, amount, transaction_type,
              category, transaction_date, id, user_id))

        conn.commit()
        conn.close()

        return redirect('/')

    cursor.execute(
        "SELECT * FROM transactions WHERE id=? AND user_id=?",
        (id, user_id)
    )

    transaction = cursor.fetchone()

    conn.close()

    if transaction is None:
        return "Transaction not found", 404

    return render_template(
        'edit_transaction.html',
        transaction=transaction
    )
    
@app.route('/expense_data')
def expense_data():
    if 'user_id' not in session:
        return jsonify({'labels': [], 'amounts': []})

    user_id = session['user_id']
    conn = sqlite3.connect('expense_tracker.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE transaction_type = 'expense' And user_id = ?
        GROUP BY category
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()

    return jsonify({
        'labels': [row[0] for row in data],
        'amounts': [row[1] for row in data]
    })


if __name__ == '__main__':
    app.run(debug=True)