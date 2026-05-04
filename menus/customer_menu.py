import getpass
from model.account import Account
from model.transaction import Transaction
from utils.ui import UI


class CustomerMenu:
    """Handles all customer-facing menu operations."""

    def __init__(self, db, user: dict):
        self.db = db
        self.user = user
        self.account_model = Account(db)
        self.transaction_model = Transaction(db)

    def run(self):
        while True:
            UI.header(f"Welcome, {self.user['full_name']}")
            choice = UI.menu("Customer Menu", [
                "View Balance",
                "Deposit Money",
                "Withdraw Money",
                "Transfer Money",
                "Transaction History",
                "Logout"
            ])

            if choice == "1":
                self._view_balance()
            elif choice == "2":
                self._deposit()
            elif choice == "3":
                self._withdraw()
            elif choice == "4":
                self._transfer()
            elif choice == "5":
                self._transaction_history()
            elif choice in ("6", "0"):
                UI.info("Logged out successfully. Goodbye!")
                break
            else:
                UI.error("Invalid option. Please try again.")

    def _view_balance(self):
        UI.header("Account Balance")
        result = self.account_model.get_balance(self.user["id"])
        if result["success"]:
            print(f"\n  Account Number : {result['account_number']}")
            print(f"  Account Type   : {result['account_type'].capitalize()}")
            print(f"  Status         : {'Active ' if result['is_active'] else 'Inactive!'}")
            print(f"  Balance        : ${result['balance']:,.2f}")
        else:
            UI.error(result["message"])

    def _deposit(self):
        UI.header("Deposit Money")
        amount = UI.get_amount("Enter deposit amount")
        if amount is None:
            return
        result = self.account_model.deposit(self.user["id"], amount)
        if result["success"]:
            UI.success(result["message"])
            print(f"  New Balance    : ${result['new_balance']:,.2f}")
        else:
            UI.error(result["message"])

    def _withdraw(self):
        UI.header("Withdraw Money")
        amount = UI.get_amount("Enter withdrawal amount")
        if amount is None:
            return
        result = self.account_model.withdraw(self.user["id"], amount)
        if result["success"]:
            UI.success(result["message"])
            print(f"  New Balance    : ${result['new_balance']:,.2f}")
        else:
            UI.error(result["message"])

    def _transfer(self):
        UI.header("Transfer Money")
        recipient = UI.input("Enter recipient account number")
        if not recipient:
            return
        amount = UI.get_amount("Enter transfer amount")
        if amount is None:
            return
        if not UI.confirm(f"Transfer ${amount:,.2f} to account {recipient}?"):
            UI.info("Transfer cancelled.")
            return
        result = self.account_model.transfer(self.user["id"], recipient, amount)
        if result["success"]:
            UI.success(result["message"])
            print(f"  New Balance    : ${result['new_balance']:,.2f}")
        else:
            UI.error(result["message"])

    def _transaction_history(self):
        UI.header("Transaction History")
        try:
            limit = int(UI.input("Show last how many transactions? (default 10)") or "10")
        except ValueError:
            limit = 10

        records = self.transaction_model.get_history(self.user["id"], limit)
        if not records:
            UI.info("No transactions found.")
            return

        rows = []
        for r in records:
            t_type = r["transaction_type"].replace("_", " ").title()
            date = str(r["created_at"])[:16]
            rows.append([r["id"], t_type, f"${float(r['amount']):,.2f}",
                         f"${float(r['balance_after']):,.2f}", r["description"], date])

        UI.print_table(
            ["ID", "Type", "Amount", "Balance After", "Description", "Date"],
            rows,
            [6, 16, 12, 15, 20, 18]
        )