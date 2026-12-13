import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"


def initialize_db():
  """Creates the expenses table if it does not already exist."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)
  conn.commit()
  conn.close()


def add_expense():
  """Prompts the user for expense details and saves them to the database."""
  try:
    amount = float(input("Enter amount (₹): "))
    if amount <= 0:
      print("Amount must be greater than zero.")
      return
  except ValueError:
    print("Invalid input. Please enter a numeric value for the amount.")
    return

  category = input("Enter category (e.g., Food, Travel, Bills, Shopping): ").strip().title()
  if not category:
    category = "General"

  description = input("Enter description (optional): ").strip()
  date_input = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()

  if not date_input:
    date_str = datetime.now().strftime("%Y-%m-%d")
  else:
    try:
      datetime.strptime(date_input, "%Y-%m-%d")
      date_str = date_input
    except ValueError:
      print("Invalid date format. Using today's date instead.")
      date_str = datetime.now().strftime("%Y-%m-%d")

  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute(
      "INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
      (date_str, category, amount, description),
  )
  conn.commit()
  conn.close()
  print("Expense added successfully!")


def view_expenses():
  """Fetches and displays all recorded expenses."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("SELECT id, date, category, amount, description FROM expenses ORDER BY date DESC")
  rows = cursor.fetchall()
  conn.close()

  if not rows:
    print("\nNo expenses recorded yet.")
    return

  print("\n" + "-" * 70)
  print(f"{'ID':<5} | {'Date':<12} | {'Category':<15} | {'Amount':<10} | {'Description'}")
  print("-" * 70)
  for row in rows:
    print(f"{row[0]:<5} | {row[1]:<12} | {row[2]:<15} | ₹{row[3]:<9.2f} | {row[4]}")
  print("-" * 70)


def view_summary():
  """Displays total spending grouped by category."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category ORDER BY SUM(amount) DESC")
  rows = cursor.fetchall()

  cursor.execute("SELECT SUM(amount) FROM expenses")
  total = cursor.fetchone()[0]
  conn.close()

  if not rows:
    print("\nNo expenses recorded yet.")
    return

  print("\n--- Spending Summary by Category ---")
  for category, cat_total in rows:
    print(f"{category:<15}: ₹{cat_total:.2f}")
  print("-" * 36)
  print(f"{'Total Spending':<15}: ₹{total:.2f}")


def delete_expense():
  """Deletes an expense record by its ID."""
  view_expenses()
  try:
    expense_id = int(input("\nEnter the ID of the expense to delete: "))
  except ValueError:
    print("Invalid ID. Please enter a number.")
    return

  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
  if cursor.rowcount > 0:
    print(f"Expense ID {expense_id} deleted.")
  else:
    print(f"No expense found with ID {expense_id}.")
  conn.commit()
  conn.close()


def main():
  initialize_db()
  while True:
    print("\n=== Personal Expense Tracker ===")
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. View Spending Summary")
    print("4. Delete an Expense")
    print("5. Exit")

    choice = input("Choose an option (1-5): ").strip()

    if choice == "1":
      add_expense()
    elif choice == "2":
      view_expenses()
    elif choice == "3":
      view_summary()
    elif choice == "4":
      delete_expense()
    elif choice == "5":
      print("Goodbye!")
      break
    else:
      print("Invalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
  main()