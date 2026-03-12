from database.connection import get_connection


class StudentRepositoryDB:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)
        self.genre_name_col = self._resolve_genre_name_column()

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def _resolve_genre_name_column(self):
        try:
            cur = self.conn.cursor()
            cur.execute("SHOW COLUMNS FROM genres LIKE 'name'")
            has_name = cur.fetchone() is not None
            if has_name:
                return 'name'
            cur.execute("SHOW COLUMNS FROM genres LIKE 'genre_name'")
            has_genre_name = cur.fetchone() is not None
            if has_genre_name:
                return 'genre_name'
        except Exception:
            pass
        return 'name'

    def get_all_books(self):
        self.refresh_connection()
        query = f"""
            SELECT b.id AS book_id, b.title, b.author, g.{self.genre_name_col} AS genre,
                   CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) as shelf_mark, b.quantity
            FROM books b
                 LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
                 LEFT JOIN genres g ON b.genre_id = g.id
            WHERE b.status = 'enabled'
            ORDER BY b.title ASC
            """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def search_books(self, search_term, genre_id=None):
        self.refresh_connection()
        query = f"""
            SELECT b.id AS book_id, b.title, b.author, g.{self.genre_name_col} AS genre,
                   CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) as shelf_mark, b.quantity
            FROM books b
                 LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
                 LEFT JOIN genres g ON b.genre_id = g.id
            WHERE b.status = 'enabled' AND (b.title LIKE %s OR b.author LIKE %s)
            """
        params = [f"%{search_term}%", f"%{search_term}%"]
        if genre_id:
            query += " AND b.genre_id = %s"
            params.append(genre_id)
        query += " ORDER BY b.title ASC"
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def filter_books_by_genre(self, genre_id):
        self.refresh_connection()
        query = f"""
            SELECT b.id AS book_id, b.title, b.author, g.{self.genre_name_col} AS genre,
                   CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) as shelf_mark, b.quantity
            FROM books b
                 LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
                 LEFT JOIN genres g ON b.genre_id = g.id
            WHERE b.status = 'enabled' AND b.genre_id = %s
            ORDER BY b.title ASC
            """
        self.cursor.execute(query, (genre_id,))
        return self.cursor.fetchall()

    def get_all_genres(self):
        self.refresh_connection()
        query = f"SELECT id, {self.genre_name_col} as genre_name FROM genres ORDER BY {self.genre_name_col} ASC"
        self.cursor.execute(query)
        return self.cursor.fetchall()
