from database.connection import get_connection

class LibArchiveModel:
    def get_archives(self, typ: str):
        typ = (typ or '').lower()
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            if typ.startswith('genre'):
                q1 = "SELECT id, name AS genre_name FROM genres WHERE is_archived=1 ORDER BY archived_at DESC, id DESC"
                q2 = "SELECT id, genre_name FROM genres WHERE is_archived=1 ORDER BY archived_at DESC, id DESC"
                try:
                    cur.execute(q1)
                except Exception:
                    cur.execute(q2)
                rows = cur.fetchall() or []
                columns = ['id', 'genre_name']

            elif 'shelf' in typ:
                q = "SELECT id, aisle, section, shelf FROM shelf_marks WHERE is_archived=1 ORDER BY archived_at DESC, id DESC"
                cur.execute(q)
                rows = cur.fetchall() or []
                columns = ['id', 'aisle', 'section', 'shelf']

            elif typ.startswith('book'):
                q1 = ("SELECT b.id AS id, b.title, b.author, g.name AS genre, "
                      "CONCAT(IFNULL(sm.aisle,''), '-', IFNULL(sm.section,''), '-', IFNULL(sm.shelf,'')) AS shelf_location "
                      "FROM books b LEFT JOIN genres g ON b.genre_id = g.id LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id "
                      "WHERE b.is_archived=1 ORDER BY b.archived_at DESC, b.id DESC")
                q2 = ("SELECT b.id AS id, b.title, b.author, g.genre_name AS genre, "
                      "CONCAT(IFNULL(sm.aisle,''), '-', IFNULL(sm.section,''), '-', IFNULL(sm.shelf,'')) AS shelf_location "
                      "FROM books b LEFT JOIN genres g ON b.genre_id = g.id LEFT JOIN shelf_marks sm ON b.shelf_mark_id = sm.id "
                      "WHERE b.is_archived=1 ORDER BY b.archived_at DESC, b.id DESC")
                try:
                    cur.execute(q1)
                except Exception:
                    cur.execute(q2)
                rows = cur.fetchall() or []
                columns = ['id', 'title', 'author', 'genre', 'shelf_location']

            else:
                q = ("SELECT br.id AS id, COALESCE(u.name, CONCAT('User ', u.id)) AS user_name, "
                     "COALESCE(b.title, '') AS title, br.borrow_date, br.due_date, br.status "
                     "FROM borrow_records br LEFT JOIN users u ON br.user_id = u.id LEFT JOIN books b ON br.book_id = b.id "
                     "WHERE br.is_archived=1 ORDER BY br.archived_at DESC, br.id DESC")
                cur.execute(q)
                rows = cur.fetchall() or []
                columns = ['id', 'user_name', 'title', 'borrow_date', 'due_date', 'status']

            return columns, rows
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass

    def count_books_for_genre(self, genre_id):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM books WHERE (is_archived=0 OR is_archived IS NULL) AND genre_id = %s", (genre_id,))
            cnt = cur.fetchone()[0]
            return int(cnt or 0)
        except Exception:
            return 0
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass

    def count_books_for_shelf(self, shelf_id):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM books WHERE (is_archived=0 OR is_archived IS NULL) AND shelf_mark_id = %s", (shelf_id,))
            cnt = cur.fetchone()[0]
            return int(cnt or 0)
        except Exception:
            return 0
        finally:
            try:
                cur.close()
                conn.close()
            except Exception:
                pass
