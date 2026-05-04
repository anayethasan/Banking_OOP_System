class Transaction:
    """Handles transaction history retrieval."""

    def __init__(self, db):
        self.db = db

    def get_history(self, user_id: int, limit: int = 10):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT t.id, t.transaction_type, t.amount, t.balance_after,
                   t.description, t.created_at
            FROM transactions t
            JOIN accounts a ON t.account_id = a.id
            WHERE a.user_id = %s
            ORDER BY t.created_at DESC
            LIMIT %s
        """, (user_id, limit))
        return cursor.fetchall()

    def get_all_transactions(self, limit: int = 20):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT t.id, t.transaction_type, t.amount, t.balance_after,
                   t.description, t.created_at,
                   a.account_number, u.full_name
            FROM transactions t
            JOIN accounts a ON t.account_id = a.id
            JOIN users u ON a.user_id = u.id
            ORDER BY t.created_at DESC
            LIMIT %s
        """, (limit,))
        return cursor.fetchall()