from database.connection import get_connection


class StudentBorrowingDB:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def get_user_borrow_records(self, user_id):
        self.refresh_connection()
        query = """
            SELECT br.id AS record_id, b.title AS book_title, br.borrow_date, br.due_date, br.return_date, br.status
            FROM borrow_records br
                 JOIN books b ON br.book_id = b.id
            WHERE br.user_id = %s
            ORDER BY br.borrow_date DESC
            """
        self.cursor.execute(query, (user_id,))
        return self.cursor.fetchall()

    def filter_by_status(self, user_id, status):
        self.refresh_connection()
        query = """
            SELECT br.id AS record_id, b.title AS book_title, br.borrow_date, br.due_date, br.return_date, br.status
            FROM borrow_records br
                 JOIN books b ON br.book_id = b.id
            WHERE br.user_id = %s AND br.status = %s
            ORDER BY br.borrow_date DESC
            """
        self.cursor.execute(query, (user_id, status))
        return self.cursor.fetchall()

    def filter_by_date(self, user_id, start_date, end_date):
        self.refresh_connection()
        query = """
            SELECT br.id AS record_id, b.title AS book_title, br.borrow_date, br.due_date, br.return_date, br.status
            FROM borrow_records br
                 JOIN books b ON br.book_id = b.id
            WHERE br.user_id = %s AND br.borrow_date BETWEEN %s AND %s
            ORDER BY br.borrow_date DESC
            """
        self.cursor.execute(query, (user_id, start_date, end_date))
        return self.cursor.fetchall()

    def filter_by_status_and_date(self, user_id, status, start_date, end_date):
        self.refresh_connection()
        query = """
            SELECT br.id AS record_id, b.title AS book_title, br.borrow_date, br.due_date, br.return_date, br.status
            FROM borrow_records br
                 JOIN books b ON br.book_id = b.id
            WHERE br.user_id = %s AND br.status = %s AND br.borrow_date BETWEEN %s AND %s
            ORDER BY br.borrow_date DESC
            """
        self.cursor.execute(query, (user_id, status, start_date, end_date))
        return self.cursor.fetchall()
