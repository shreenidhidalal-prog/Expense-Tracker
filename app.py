
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection, create_table
from datetime import date

app = Flask(__name__)
app.secret_key = "expense-tracker-secret"

create_table()


@app.route("/")
def index():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM expenses ORDER BY date DESC, id DESC"
    ).fetchall()

    connection.close()

    expenses = []
    for row in rows:
        item = dict(row)
        item["kind"] = (
            item.get("expense_type")
            or item.get("type")
            or "Expense"
        ).title()
        expenses.append(item)

    income_total = sum(
        item["amount"] for item in expenses
        if item["kind"] == "Income"
    )

    expense_total = sum(
        item["amount"] for item in expenses
        if item["kind"] != "Income"
    )

    balance = income_total - expense_total

    categories = {}
    for item in expenses:
        if item["kind"] != "Income":
            category = item["category"]
            categories[category] = (
                categories.get(category, 0) + item["amount"]
            )

    return render_template(
        "index.html",
        expenses=expenses,
        income_total=income_total,
        total_income=income_total,
        expense_total=expense_total,
        total_expenses=expense_total,
        balance=balance,
        transaction_count=len(expenses),
        categories=categories,
        today=date.today().isoformat()
    )


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    category = request.form.get("category", "Other")
    transaction_date = request.form.get("date", date.today().isoformat())
    payment_method = request.form.get("payment_method", "Cash")
    expense_type = request.form.get("expense_type", "Expense")

    if not title or not amount_text:
        flash("Please enter a title and amount.", "error")
        return redirect(url_for("index"))

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a valid positive amount.", "error")
        return redirect(url_for("index"))

    if expense_type not in ["Expense", "Income"]:
        expense_type = "Expense"

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO expenses
        (title, amount, category, date, payment_method, type, expense_type)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            amount,
            category,
            transaction_date,
            payment_method,
            expense_type,
            expense_type
        )
    )

    connection.commit()
    connection.close()

    flash("Transaction added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    connection.commit()
    connection.close()

    flash("Transaction deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
