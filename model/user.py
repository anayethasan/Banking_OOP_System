import hashlib
import random
import string


class User:
    """Represents a bank user (customer or admin)."""

    def __init__(self, db):
        self.db = db

    @staticmethod
    def hash_password(password: str):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, full_name: str, username: str, password: str) -> dict:
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return {"success": False, "message": "Username already exists."}

        hashed = self.hash_password(password)
        cursor.execute("""
            INSERT INTO users (full_name, username, password, role)
            VALUES (%s, %s, %s, 'customer')
        """, (full_name, username, hashed))
        self.db.commit()
        user_id = cursor.lastrowid

        # Auto-create a savings account
        account_number = self._generate_account_number()
        cursor.execute("""
            INSERT INTO accounts (user_id, account_number, account_type, balance)
            VALUES (%s, %s, 'savings', 0.00)
        """, (user_id, account_number))
        self.db.commit()

        return {
            "success": True,
            "message": f"Account created! Your account number: {account_number}",
            "account_number": account_number
        }

    def login(self, username: str, password: str) -> dict:
        cursor = self.db.get_cursor()
        hashed = self.hash_password(password)

        # Fetch by username first, then verify password in Python
        # This avoids any MySQL Connector parameter binding edge cases
        cursor.execute(
            "SELECT id, full_name, username, password, role FROM users WHERE username = %s",
            (username,)
        )
        user = cursor.fetchone()
        if user and user["password"] == hashed:
            # Remove password from returned dict
            return {"success": True, "user": {k: v for k, v in user.items() if k != "password"}}
        return {"success": False, "message": "Invalid username or password."}

    def get_all_users(self):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT u.id, u.full_name, u.username, u.role, u.created_at,
                   a.account_number, a.balance, a.is_active, a.account_type
            FROM users u
            LEFT JOIN accounts a ON u.id = a.user_id
            WHERE u.role = 'customer'
            ORDER BY u.created_at DESC
        """)
        return cursor.fetchall()

    def toggle_account_status(self, account_number: str):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT is_active FROM accounts WHERE account_number = %s", (account_number,))
        acc = cursor.fetchone()
        if not acc:
            return {"success": False, "message": "Account not found."}
        new_status = not acc["is_active"]
        cursor.execute("UPDATE accounts SET is_active = %s WHERE account_number = %s", (new_status, account_number))
        self.db.commit()
        status_str = "activated" if new_status else "deactivated"
        return {"success": True, "message": f"Account {account_number} has been {status_str}."}

    def delete_user(self, username: str):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id FROM users WHERE username = %s AND role = 'customer'", (username,))
        user = cursor.fetchone()
        if not user:
            return {"success": False, "message": "User not found."}
        # Delete transactions, accounts, then user
        cursor.execute("DELETE t FROM transactions t JOIN accounts a ON t.account_id = a.id WHERE a.user_id = %s", (user["id"],))
        cursor.execute("DELETE FROM accounts WHERE user_id = %s", (user["id"],))
        cursor.execute("DELETE FROM users WHERE id = %s", (user["id"],))
        self.db.commit()
        return {"success": True, "message": f"User '{username}' deleted successfully."}

    @staticmethod
    def _generate_account_number():
        return "ACC" + "".join(random.choices(string.digits, k=10))