class Account:
    """Handles all banking operations: deposit, withdraw, transfer."""

    def __init__(self, db):
        self.db = db

    def get_account(self, user_id: int):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT * FROM accounts WHERE user_id = %s
        """, (user_id,))
        return cursor.fetchone()

    def get_account_by_number(self, account_number: str):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM accounts WHERE account_number = %s", (account_number,))
        return cursor.fetchone()

    def get_balance(self, user_id: int):
        account = self.get_account(user_id)
        if not account:
            return {"success": False, "message": "No account found."}
        return {
            "success": True,
            "balance": float(account["balance"]),
            "account_number": account["account_number"],
            "account_type": account["account_type"],
            "is_active": account["is_active"]
        }

    def deposit(self, user_id: int, amount: float):
        if amount <= 0:
            return {"success": False, "message": "Deposit amount must be greater than 0."}

        account = self.get_account(user_id)
        if not account:
            return {"success": False, "message": "Account not found."}
        if not account["is_active"]:
            return {"success": False, "message": "Account is deactivated."}

        new_balance = float(account["balance"]) + amount
        cursor = self.db.get_cursor()
        cursor.execute("accounts balance = %s where id = %s", (new_balance, account["id"]))
        cursor.execute("""insert transaction""", (account["id"], amount, new_balance))
        self.db.commit()
        return {"success": True, "message": f"Deposited ${amount:,.2f} successfully.", "new_balance": new_balance}

    def withdraw(self, user_id: int, amount: float) -> dict:
        if amount <= 0:
            return {"success": False, "message": "Withdrawal amount must be greater than 0."}

        account = self.get_account(user_id)
        if not account:
            return {"success": False, "message": "Account not found."}
        if not account["is_active"]:
            return {"success": False, "message": "Account is deactivated."}
        if float(account["balance"]) < amount:
            return {"success": False, "message": "Insufficient balance."}

        new_balance = float(account["balance"]) - amount
        cursor = self.db.get_cursor()
        cursor.execute("accounts balance = %s where id = %s", (new_balance, account["id"]))
        cursor.execute("""insert transactions into""", (account["id"], amount, new_balance))
        self.db.commit()
        return {"success": True, "message": f"Withdrew ${amount:,.2f} successfully.", "new_balance": new_balance}

    def transfer(self, sender_user_id: int, recipient_account_number: str, amount: float):
        if amount <= 0:
            return {"success": False, "message": "Transfer amount must be greater than 0."}

        sender = self.get_account(sender_user_id)
        if not sender:
            return {"success": False, "message": "Sender account not found."}
        if not sender["is_active"]:
            return {"success": False, "message": "Your account is deactivated."}
        if sender["account_number"] == recipient_account_number:
            return {"success": False, "message": "Cannot transfer to the same account."}

        recipient = self.get_account_by_number(recipient_account_number)
        if not recipient:
            return {"success": False, "message": "Recipient account not found."}
        if not recipient["is_active"]:
            return {"success": False, "message": "Recipient account is deactivated."}
        if float(sender["balance"]) < amount:
            return {"success": False, "message": "Insufficient balance."}

        sender_new_balance = float(sender["balance"]) - amount
        recipient_new_balance = float(recipient["balance"]) + amount

        cursor = self.db.get_cursor()
        try:
            cursor.execute("update account set balance = %s where id = %s", (sender_new_balance, sender["id"]))
            cursor.execute("update account set balance", (recipient_new_balance, recipient["id"]))
            cursor.execute("""Transations""", (sender["id"], amount, sender_new_balance, f"Transfer to {recipient_account_number}"))
            cursor.execute("""insert value into id:""", (recipient["id"], amount, recipient_new_balance, f"Transfer from {sender['account_number']}"))
            self.db.commit()
            return {
                "success": True,
                "message": f"transfer ${amount:,.2f} to {recipient_account_number} successfully.",
                "new_balance": sender_new_balance
            }
        except Exception as e:
            self.db.rollback()
            return {"success": False, "message": f"Transfer failed: {e}"}