import getpass
import sys
import os

# Ensure imports work from project root
sys.path.insert(0, os.path.dirname(__file__))

from database import Database
from model.user import User
from menus.customer_menu import CustomerMenu
from menus.admin_menu import AdminMenu
from utils.ui import UI


class BankApp:
    """Main Bank Management System Application."""

    def __init__(self):
        UI.header("Bank Management System")
        print("\n  Initializing system...")
        self.db = Database()
        self.user_model = User(self.db)

    def run(self):
        while True:
            UI.header("Bank Management System")
            choice = UI.menu("Main Menu", [
                "Login",
                "Register New Account",
            ])

            if choice == "1":
                self._login()
            elif choice == "2":
                self._register()
            elif choice == "0":
                UI.info("Thank you for using our Bank System. Goodbye!")
                self.db.close()
                sys.exit(0)
            else:
                UI.error("Invalid option.")

    def _login(self):
        UI.header("Login")
        username = UI.input("Username")
        password = getpass.getpass("Password: ")

        result = self.user_model.login(username, password)
        if not result["success"]:
            UI.error(result["message"])
            return

        user = result["user"]
        UI.success(f"Login successful! Welcome, {user['full_name']}.")

        if user["role"] == "admin":
            AdminMenu(self.db, user).run()
        else:
            CustomerMenu(self.db, user).run()

    def _register(self):
        UI.header("Register New Account")
        full_name = UI.input("Full Name")
        if not full_name:
            UI.error("Full name cannot be empty.")
            return

        username = UI.input("Choose a Username")
        if not username or len(username) < 3:
            UI.error("Username must be at least 3 characters.")
            return

        password = getpass.getpass("Choose a Password: ")
        if len(password) < 6:
            UI.error("Password must be at least 6 characters.")
            return

        confirm = getpass.getpass("Confirm Password: ")
        if password != confirm:
            UI.error("Passwords do not match.")
            return

        result = self.user_model.register(full_name, username, password)
        if result["success"]:
            UI.success(result["message"])
        else:
            UI.error(result["message"])


if __name__ == "__main__":
    app = BankApp()
    app.run()