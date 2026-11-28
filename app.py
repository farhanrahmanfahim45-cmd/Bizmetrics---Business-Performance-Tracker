# BizMetrics One - Business Performance Analyzer (MIS306)
# A Flask + SQLite web app. This same file is displayed on the web page.
#
# Where the nine MIS306 requirements appear in this file:
#   1. User input ......... input() in the __main__ block at the bottom
#   2. Variables / types .. business, revenue, margin, total, today, amount
#   3. Conditionals ....... if / elif / else in index(), if in add() and init_db()
#   4. Loops .............. for loops in init_db() and index()
#   5. Data structures .... CATEGORIES (dict), SAMPLES (list of tuples), totals, months
#   6. Functions .......... db, init_db, taka, read_source, index, add, delete
#   7. F-strings .......... taka() and the welcome message at the bottom
#   8. Exception handling . try / except in add() and read_source()
#   9. Python modules ..... os, sqlite3, datetime, flask

import os
import sqlite3
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
business = "UrbanThread BD"
# This page displays its own source code. It is meant for local study and the viva.
# Before deploying publicly, decide on purpose: set SHOW_SOURCE = False to hide it.
SHOW_SOURCE = True
DB = "/tmp/bizmetrics.db" if os.environ.get("VERCEL") else "bizmetrics.db"
CATEGORIES = {"Sale": ["Clothing", "Footwear", "Accessories", "Other"],
              "Expense": ["Rent", "Marketing", "Utilities", "Supplies", "Salaries", "Other"]}
SAMPLES = [("Sale", "Winter collection", "Clothing", 185000, 100), ("Expense", "Shop rent", "Rent", 45000, 95),
           ("Sale", "Panjabi bulk order", "Clothing", 142000, 65), ("Sale", "Belts and wallets", "Accessories", 38500, 62),
           ("Expense", "Facebook ads", "Marketing", 18000, 60), ("Expense", "Staff salaries", "Salaries", 60000, 35),
           ("Sale", "Eid collection", "Clothing", 168000, 33), ("Expense", "Fabric and stock", "Supplies", 90000, 30),
           ("Sale", "Sneakers and sandals", "Footwear", 54000, 5), ("Expense", "Electricity bill", "Utilities", 9500, 3)]

def db(sql, args=()):
    # One helper for every SQL command: open the database, run the SQL, return the rows
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        return con.execute(sql, args).fetchall()

def init_db():
    db("CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, "
       "type TEXT, description TEXT, category TEXT, amount REAL, date TEXT)")
    if not db("SELECT id FROM transactions"):
        # Empty table: loop through the sample data and insert each record
        for kind, text, category, amount, days_ago in SAMPLES:
            db("INSERT INTO transactions (type, description, category, amount, date) VALUES (?, ?, ?, ?, ?)",
               (kind, text, category, amount, str(date.today() - timedelta(days=days_ago))))

@app.template_filter()
def taka(value):
    # Formats a number as money in the HTML template, e.g. 1500 -> ৳1,500.00
    return f"-৳{-value:,.2f}" if value < 0 else f"৳{value:,.2f}"

def read_source():
    # Reads this very file, so the code shown on the page is never a separate copy
    try:
        with open(__file__, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return "# The source file could not be read."

@app.route("/")
def index():
    rows = db("SELECT * FROM transactions ORDER BY date DESC, id DESC")
    totals = {"Sale": 0, "Expense": 0}
    months = {}
    for r in rows:
        totals[r["type"]] += r["amount"]
        months.setdefault(r["date"][:7], {"Sale": 0, "Expense": 0})[r["type"]] += r["amount"]
    revenue, expenses = totals["Sale"], totals["Expense"]
    profit = revenue - expenses
    margin = profit / revenue * 100 if revenue > 0 else 0
    if profit > 0:
        status = "Profitable"
    elif profit == 0:
        status = "Break-even"
    else:
        status = "Loss"
    source = read_source() if SHOW_SOURCE else None
    return render_template("index.html", name=business, rows=rows[:10], total=len(rows), revenue=revenue,
                           expenses=expenses, profit=profit, margin=margin, status=status, months=months,
                           categories=CATEGORIES, today=date.today(), source=source)

@app.route("/add", methods=["POST"])
def add():
    f = request.form
    try:
        amount = float(f["amount"])
        date.fromisoformat(f["date"])
        if 0 < amount < 1e9 and f["description"].strip() and f["category"] in CATEGORIES[f["type"]]:
            db("INSERT INTO transactions (type, description, category, amount, date) VALUES (?, ?, ?, ?, ?)",
               (f["type"], f["description"].strip(), f["category"], amount, f["date"]))
            return redirect("/")
    except (ValueError, KeyError):
        pass
    return redirect("/?error=1")

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    db("DELETE FROM transactions WHERE id = ?", (id,))
    return redirect("/")

init_db()

if __name__ == "__main__":
    business = input("Enter your business name (Enter = UrbanThread BD): ").strip() or business
    print(f"Welcome to BizMetrics One, {business}! Open http://127.0.0.1:5000")
    app.run()
