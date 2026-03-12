from database.connection import get_connection


class BooksDB:
    """Database repository for book-related persistence operations."""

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
        """Support both genres.name and genres.genre_name column names."""
        cur = None
        try:
            cur = self.conn.cursor()
            cur.execute("SHOW COLUMNS FROM genres LIKE 'name'")
            if cur.fetchone() is not None:
                return "name"

            cur.execute("SHOW COLUMNS FROM genres LIKE 'genre_name'")
            if cur.fetchone() is not None:
                return "genre_name"
        except Exception:
            pass
        finally:
            try:
                if cur is not None:
                    cur.close()
            except Exception:
                pass

        return "name"

    def add_book(self, title, author, genre_id, shelf_mark_id, quantity):
        self.refresh_connection()
        query = """
            INSERT INTO books (title, author, genre_id, shelf_mark_id, quantity)
            VALUES (%s, %s, %s, %s, %s)
        """
        self.cursor.execute(query, (title, author, genre_id, shelf_mark_id, quantity))
        self.conn.commit()
        return True

    def edit_book(self, book_id, title, author, genre_id, shelf_mark_id, quantity):
        self.refresh_connection()
        query = """
            UPDATE books
            SET title=%s, author=%s, genre_id=%s, shelf_mark_id=%s, quantity=%s
            WHERE id=%s
        """
        self.cursor.execute(query, (title, author, genre_id, shelf_mark_id, quantity, book_id))
        self.conn.commit()
        return True

    def delete_book(self, book_id):
        self.refresh_connection()
        self.cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
        self.conn.commit()
        return True

    def archive_book(self, book_id, archived_by=None):
        """Soft-archive a book so it appears in archive views instead of hard-deleting."""
        self.refresh_connection()

        try:
            if archived_by:
                q = """
                    UPDATE books
                    SET is_archived=1, archived_at=NOW(), archived_by=%s
                    WHERE id=%s AND (is_archived=0 OR is_archived IS NULL)
                """
                self.cursor.execute(q, (archived_by, book_id))
            else:
                q = """
                    UPDATE books
                    SET is_archived=1, archived_at=NOW()
                    WHERE id=%s AND (is_archived=0 OR is_archived IS NULL)
                """
                self.cursor.execute(q, (book_id,))
            self.conn.commit()
            return self.cursor.rowcount > 0

        except Exception:
            try:
                if archived_by:
                    q = """
                        UPDATE books
                        SET is_archived=1, archived_at=NOW(), deleted_by=%s
                        WHERE id=%s AND (is_archived=0 OR is_archived IS NULL)
                    """
                    self.cursor.execute(q, (archived_by, book_id))
                else:
                    q = """
                        UPDATE books
                        SET is_archived=1, archived_at=NOW()
                        WHERE id=%s AND (is_archived=0 OR is_archived IS NULL)
                    """
                    self.cursor.execute(q, (book_id,))
                self.conn.commit()
                return self.cursor.rowcount > 0
            except Exception:
                return False

    def get_all_books(self):
        self.refresh_connection()
        q = f"""
            SELECT
                b.id AS book_id,
                b.title,
                b.author,
                g.{self.genre_name_col} AS genre,
                b.genre_id,
                b.shelf_mark_id,
                CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) AS shelf_location,
                b.quantity
            FROM books b
            LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
            LEFT JOIN genres g ON b.genre_id = g.id
            WHERE (b.is_archived = 0 OR b.is_archived IS NULL)
            ORDER BY b.id DESC
        """
        self.cursor.execute(q)
        return self.cursor.fetchall()

    def search_books(self, search_term, genre_id=None):
        self.refresh_connection()
        query = f"""
            SELECT
                b.id AS book_id,
                b.title,
                b.author,
                g.{self.genre_name_col} AS genre,
                b.genre_id,
                b.shelf_mark_id,
                CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) AS shelf_location,
                b.quantity
            FROM books b
            LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
            LEFT JOIN genres g ON b.genre_id = g.id
            WHERE (b.title LIKE %s OR b.author LIKE %s)
              AND (b.is_archived = 0 OR b.is_archived IS NULL)
        """
        params = [f"%{search_term}%", f"%{search_term}%"]

        if genre_id:
            query += " AND b.genre_id = %s"
            params.append(genre_id)

        query += " ORDER BY b.id DESC"
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def get_book_by_id(self, book_id):
        self.refresh_connection()
        query = f"""
            SELECT
                b.id AS book_id,
                b.title,
                b.author,
                b.genre_id,
                g.{self.genre_name_col} AS genre,
                b.shelf_mark_id,
                sm.aisle,
                sm.section,
                sm.shelf,
                CONCAT(sm.aisle, '-', sm.section, '-', sm.shelf) AS shelf_location,
                b.quantity
            FROM books b
            LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id
            LEFT JOIN genres g ON b.genre_id = g.id
            WHERE b.id=%s
        """
        self.cursor.execute(query, (book_id,))
        return self.cursor.fetchone()

    def get_total_books(self):
        self.refresh_connection()
        self.cursor.execute("SELECT COALESCE(SUM(quantity), 0) AS total_books FROM books")
        row = self.cursor.fetchone()
        return row["total_books"] if row else 0

    def get_borrowed_books(self):
        self.refresh_connection()
        self.cursor.execute("SELECT COUNT(*) AS borrowed FROM borrow_records WHERE return_date IS NULL")
        row = self.cursor.fetchone()
        return row["borrowed"] if row else 0

    def get_returned_books(self):
        self.refresh_connection()
        self.cursor.execute("SELECT COUNT(*) AS returned FROM borrow_records WHERE return_date IS NOT NULL")
        row = self.cursor.fetchone()
        return row["returned"] if row else 0

    def get_returned_today(self):
        self.refresh_connection()
        self.cursor.execute(
            "SELECT COUNT(*) AS returned_today "
            "FROM borrow_records "
            "WHERE return_date IS NOT NULL AND DATE(return_date) = CURDATE()"
        )
        row = self.cursor.fetchone()
        return row["returned_today"] if row else 0

    def get_overdue_books(self):
        self.refresh_connection()
        self.cursor.execute(
            "SELECT COUNT(*) AS overdue "
            "FROM borrow_records "
            "WHERE return_date IS NULL AND due_date < CURDATE()"
        )
        row = self.cursor.fetchone()
        return row["overdue"] if row else 0

    def get_all_genres(self):
        self.refresh_connection()
        query = f"SELECT id, {self.genre_name_col} AS genre_name FROM genres WHERE (is_archived = 0 OR is_archived IS NULL) ORDER BY {self.genre_name_col} ASC"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_all_shelf_marks(self):
        self.refresh_connection()
        query = """
            SELECT
                id,
                CONCAT(aisle, '-', section, '-', shelf) AS location_display,
                aisle,
                section,
                shelf
            FROM shelf_marks
            WHERE (is_archived = 0 OR is_archived IS NULL)
            ORDER BY aisle, section, shelf
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def count_borrow_records_for_book(self, book_id):
        """Return number of borrow_records referencing this book (any status)."""
        self.refresh_connection()
        try:
            self.cursor.execute("SELECT COUNT(*) AS c FROM borrow_records WHERE book_id = %s", (book_id,))
            row = self.cursor.fetchone()
            return int(row.get('c', row.get('C', 0))) if row else 0
        except Exception:
            try:
                self.cursor.execute("SELECT COUNT(*) FROM borrow_records WHERE book_id = %s", (book_id,))
                r = self.cursor.fetchone()
                if isinstance(r, tuple) or isinstance(r, list):
                    return int(r[0])
            except Exception:
                return 0
        return 0
