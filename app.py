# BizMetrics One - Business Performance Analyzer (simple console version)
# MIS306 project: tracks sales and expenses and shows profit and margin

# Requirements:
# 1. User input
# 2. Variables and data types
# 3. Conditional statements
# 4. Loops
# 5. Data structures
# 6. Functions
# 7. F-strings
# 8. Exception handling
# 9. Python modules

# Import Python modules
import json
import os
from datetime import date, timedelta

# File where all transactions are saved
FILE = "transactions.json"

# Variable with a default business name
business = "UrbanThread BD"


# Step 1: Store categories in a dictionary (each value is a list)

categories = {
    "Sale": ["Clothing", "Footwear", "Accessories", "Other"],
    "Expense": ["Rent", "Marketing", "Utilities", "Supplies", "Salaries", "Other"]
}

# Sample data: (type, description, category, amount, days ago)
samples = [
    ("Sale", "Winter collection", "Clothing", 185000, 100),
    ("Expense", "Shop rent", "Rent", 45000, 95),
    ("Sale", "Panjabi bulk order", "Clothing", 142000, 65),
    ("Sale", "Belts and wallets", "Accessories", 38500, 62),
    ("Expense", "Facebook ads", "Marketing", 18000, 60),
    ("Expense", "Staff salaries", "Salaries", 60000, 35),
    ("Sale", "Eid collection", "Clothing", 168000, 33),
    ("Expense", "Fabric and stock", "Supplies", 90000, 30),
    ("Sale", "Sneakers and sandals", "Footwear", 54000, 5),
    ("Expense", "Electricity bill", "Utilities", 9500, 3)
]


# Step 2: Create functions

# Function to format a number as money
def taka(value):

    if value < 0:
        return f"-৳{-value:,.2f}"

    return f"৳{value:,.2f}"


# Function to convert text to a number (returns None if it is not a number)
def to_number(text):

    try:
        return float(text)

    except ValueError:
        return None


# Function to create the sample transactions
def make_samples():

    data = []
    number = 1

    for kind, text, category, amount, days_ago in samples:
        day = date.today() - timedelta(days=days_ago)

        data.append({
            "id": number,
            "type": kind,
            "description": text,
            "category": category,
            "amount": amount,
            "date": str(day)
        })

        number = number + 1

    return data


# Function to load transactions from the file
def load_data():

    if os.path.exists(FILE):

        try:
            with open(FILE, encoding="utf-8") as f:
                return json.load(f)

        except ValueError:
            print("Saved file is damaged. Loading sample data instead.")

    return make_samples()


# Function to save transactions to the file
def save_data():

    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(transactions, f, indent=2)


# Function to sort transactions (newest first)
def sort_key(item):
    return (item["date"], item["id"])


# Function to calculate total revenue and total expenses
def calculate_totals():

    revenue = 0
    expenses = 0

    for item in transactions:

        if item["type"] == "Sale":
            revenue = revenue + item["amount"]

        else:
            expenses = expenses + item["amount"]

    return revenue, expenses


# Function to show the business summary
def show_summary():

    revenue, expenses = calculate_totals()
    profit = revenue - expenses

    # Profit margin cannot be calculated when there is no revenue
    if revenue > 0:
        margin = profit / revenue * 100

    else:
        margin = 0

    # Decide the business status
    if profit > 0:
        status = "Profitable"

    elif profit == 0:
        status = "Break-even"

    else:
        status = "Loss"

    print(f"\n========== SUMMARY OF {business.upper()} ==========")
    print(f"Total Revenue  : {taka(revenue)}")
    print(f"Total Expenses : {taka(expenses)}")
    print(f"Net Profit     : {taka(profit)}")
    print(f"Profit Margin  : {margin:.1f}%")
    print(f"Status         : {status}")
    print(f"Transactions   : {len(transactions)}")


# Function to show the latest 10 transactions
def show_transactions():

    print("\n========== RECENT TRANSACTIONS ==========")

    if len(transactions) == 0:
        print("No transactions yet.")
        return

    print(f"{'ID':<5}{'Date':<12}{'Type':<9}{'Category':<13}{'Description':<24}{'Amount':>14}")

    latest = sorted(transactions, key=sort_key, reverse=True)

    for item in latest[:10]:
        print(f"{item['id']:<5}{item['date']:<12}{item['type']:<9}{item['category']:<13}"
              f"{item['description']:<24}{taka(item['amount']):>14}")


# Function to add a sale or an expense
def add_transaction(kind):

    print(f"\n========== ADD {kind.upper()} ==========")

    description = input("Description: ").strip()

    if description == "":
        print("Description cannot be empty.")
        return

    # Show the categories for this type
    options = categories[kind]

    for number, name in enumerate(options, 1):
        print(f"{number}. {name}")

    pick = input("Select a category number: ").strip()

    if not pick.isdigit() or int(pick) < 1 or int(pick) > len(options):
        print("Invalid category!")
        return

    category = options[int(pick) - 1]

    amount = to_number(input("Amount in taka: "))

    if amount is None or not 0 < amount < 1e9:
        print("Invalid amount! Enter a number above zero.")
        return

    day = input(f"Date as YYYY-MM-DD (Enter = {date.today()}): ").strip()

    if day == "":
        day = str(date.today())

    # Check that the date is valid
    try:
        date.fromisoformat(day)

    except ValueError:
        print("Invalid date!")
        return

    # Give the new transaction the next ID number
    new_id = 1

    for item in transactions:
        if item["id"] >= new_id:
            new_id = item["id"] + 1

    transactions.append({
        "id": new_id,
        "type": kind,
        "description": description,
        "category": category,
        "amount": amount,
        "date": day
    })

    save_data()

    print(f"{kind} of {taka(amount)} added successfully!")


# Function to delete a transaction
def delete_transaction():

    show_transactions()

    text = input("\nEnter the ID to delete (Enter = cancel): ").strip()

    if not text.isdigit():
        print("Nothing deleted.")
        return

    for item in transactions:

        if item["id"] == int(text):
            transactions.remove(item)
            save_data()
            print(f"Deleted: {item['description']}")
            return

    print("No transaction found with that ID.")


# Function to draw a simple bar (1 # = ৳10,000, maximum 30)
def bar(value):
    return "#" * min(int(value / 10000), 30)


# Function to show monthly revenue and expenses
def show_monthly():

    months = {}

    for item in transactions:
        month = item["date"][:7]

        if month not in months:
            months[month] = {"Sale": 0, "Expense": 0}

        months[month][item["type"]] += item["amount"]

    print("\n========== MONTHLY REVENUE VS EXPENSES ==========")

    if len(months) == 0:
        print("No data yet.")
        return

    for month in sorted(months):
        sales = months[month]["Sale"]
        spent = months[month]["Expense"]

        print(f"\n{month}")
        print(f"  Revenue  {bar(sales):<30} {taka(sales)}")
        print(f"  Expenses {bar(spent):<30} {taka(spent)}")


# Step 3: Store the menu in a dictionary

menu = {
    "1": "View Business Summary",
    "2": "Add Sale",
    "3": "Add Expense",
    "4": "View Recent Transactions",
    "5": "Delete Transaction",
    "6": "Monthly Revenue vs Expenses",
    "7": "Exit"
}


# Step 4: Main program using a while loop

business = input("Enter your business name (Enter = UrbanThread BD): ").strip() or business

# Create the list that stores all transactions
transactions = load_data()
save_data()

print(f"\nWelcome to BizMetrics One, {business}!")

choice = ""

while choice != "7":

    print("\n========== BIZMETRICS ONE ==========")

    # Display the menu
    for key, value in menu.items():
        print(f"{key}. {value}")

    choice = input("\nSelect an option (1-7): ").strip()

    if choice == "1":
        show_summary()

    elif choice == "2":
        add_transaction("Sale")

    elif choice == "3":
        add_transaction("Expense")

    elif choice == "4":
        show_transactions()

    elif choice == "5":
        delete_transaction()

    elif choice == "6":
        show_monthly()

    elif choice == "7":
        print("Thank you for using BizMetrics One!")

    else:
        print("Invalid option! Please select again.")
