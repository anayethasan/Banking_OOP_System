from model.user import User
from model.transaction import Transaction
from utils.ui import UI


class AdminMenu:
    """Handles all admin panel operations."""

    def __init__(self, db, admin: dict):
        self.db = db
        self.admin = admin
        self.user_model = User(db)
        self.transaction_model = Transaction(db)

    def run(self):
        while True:
            UI.header(f"Admin Panel — {self.admin['full_name']}")
            choice = UI.menu("Admin Menu", [
                "View All Customers",
                "View All Transactions",
                "Toggle Account Status (Activate/Deactivate)",
                "Delete Customer",
                "Logout"
            ])

            if choice == "1":
                self._view_all_customers()
            elif choice == "2":
                self._view_all_transactions()
            elif choice == "3":
                self._toggle_account()
            elif choice == "4":
                self._delete_customer()
            elif choice in ("5", "0"):
                UI.info("Admin logged out. Goodbye!")
                break
            else:
                UI.error("Invalid option.")

    def _view_all_customers(self):
        UI.header("All Customers")
        customers = self.user_model.get_all_users()
        if not customers:
            UI.info("No customers registered yet.")
            return

        rows = []
        for c in customers:
            status = "Active" if c.get("is_active") else "Inactive"
            balance = f"${float(c['balance']):,.2f}" if c.get("balance") is not None else "N/A"
            date = str(c["created_at"])[:10]
            rows.append([c["id"], c["full_name"], c["username"],
                         c.get("account_number", "N/A"), balance, status, date])

        UI.print_table(
            ["ID", "Full Name", "Username", "Account No.", "Balance", "Status", "Joined"],
            rows,
            [5, 20, 15, 16, 12, 10, 12]
        )

    def _view_all_transactions(self):
        UI.header("All Transactions")
        try:
            limit = int(UI.input("Show last how many records? (default 20)") or "20")
        except ValueError:
            limit = 20

        records = self.transaction_model.get_all_transactions(limit)
        if not records:
            UI.info("No transactions found.")
            return

        rows = []
        for r in records:
            t_type = r["transaction_type"].replace("_", " ").title()
            date = str(r["created_at"])[:16]
            rows.append([r["id"], r["full_name"], r["account_number"],
                         t_type, f"${float(r['amount']):,.2f}", date])

        UI.print_table(
            ["ID", "Customer", "Account No.", "Type", "Amount", "Date"],
            rows,
            [5, 20, 16, 16, 12, 18]
        )

    def _toggle_account(self):
        UI.header("Toggle Account Status")
        self._view_all_customers()
        account_number = UI.input("Enter account number to toggle")
        if not account_number:
            return
        if not UI.confirm(f"Toggle status of account {account_number}?"):
            return
        result = self.user_model.toggle_account_status(account_number)
        if result["success"]:
            UI.success(result["message"])
        else:
            UI.error(result["message"])

    def _delete_customer(self):
        UI.header("Delete Customer")
        self._view_all_customers()
        username = UI.input("Enter username to delete")
        if not username:
            return
        if not UI.confirm(f"Permanently delete customer '{username}' and all their data?"):
            UI.info("Deletion cancelled.")
            return
        result = self.user_model.delete_user(username)
        if result["success"]:
            UI.success(result["message"])
        else:
            UI.error(result["message"])