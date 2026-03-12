from database.connection import get_connection


def get_all_genres():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = "SELECT id, name AS genre_name FROM genres WHERE (is_archived = 0 OR is_archived IS NULL) ORDER BY id ASC"
    try:
        cur.execute(query)
        rows = cur.fetchall()
    except Exception:
        query2 = "SELECT id, genre_name FROM genres WHERE (is_archived = 0 OR is_archived IS NULL) ORDER BY id ASC"
        cur.execute(query2)
        rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def add_genre(genre_name):
    conn = get_connection()
    cur = conn.cursor()
    try:
        query = "INSERT INTO genres (name) VALUES (%s)"
        cur.execute(query, (genre_name,))
    except Exception:
        query = "INSERT INTO genres (genre_name) VALUES (%s)"
        cur.execute(query, (genre_name,))
    conn.commit()
    cur.close()
    conn.close()
    return True


def edit_genre(genre_id, genre_name):
    conn = get_connection()
    cur = conn.cursor()
    try:
        query = "UPDATE genres SET name = %s WHERE id = %s"
        cur.execute(query, (genre_name, genre_id))
    except Exception:
        query = "UPDATE genres SET genre_name = %s WHERE id = %s"
        cur.execute(query, (genre_name, genre_id))
    conn.commit()
    cur.close()
    conn.close()
    return True


def delete_genre(genre_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            query = "UPDATE genres SET is_archived=1, archived_at=NOW() WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
            cur.execute(query, (genre_id,))
            conn.commit()
            if cur.rowcount > 0:
                cur.close()
                conn.close()
                return True
        except Exception:
            query = "UPDATE genres SET is_archived=1, archived_at=NOW(), deleted_by=NULL WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
            cur.execute(query, (genre_id,))
            conn.commit()
            if cur.rowcount > 0:
                cur.close()
                conn.close()
                return True
    except Exception:
        pass

    query = "DELETE FROM genres WHERE id = %s"
    cur.execute(query, (genre_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True


def get_all_shelf_marks():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = "SELECT id, aisle, section, shelf FROM shelf_marks WHERE (is_archived = 0 OR is_archived IS NULL) ORDER BY id ASC"
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def add_shelf_mark(aisle, section, shelf):
    conn = get_connection()
    cur = conn.cursor()
    query = "INSERT INTO shelf_marks (aisle, section, shelf) VALUES (%s, %s, %s)"
    cur.execute(query, (aisle, section, shelf))
    conn.commit()
    cur.close()
    conn.close()
    return True


def edit_shelf_mark(shelf_id, aisle, section, shelf):
    conn = get_connection()
    cur = conn.cursor()
    query = """UPDATE shelf_marks 
               SET aisle = %s, section = %s, shelf = %s 
               WHERE id = %s"""
    cur.execute(query, (aisle, section, shelf, shelf_id))
    conn.commit()
    cur.close()
    conn.close()
    return True


def delete_shelf_mark(shelf_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        query = "UPDATE shelf_marks SET is_archived=1, archived_at=NOW() WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
        cur.execute(query, (shelf_id,))
        conn.commit()
        if cur.rowcount > 0:
            cur.close()
            conn.close()
            return True
    except Exception:
        pass

    query = "DELETE FROM shelf_marks WHERE id = %s"
    cur.execute(query, (shelf_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True


def count_books_by_genre(genre_id):
    """Return number of non-archived books using this genre."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        query = "SELECT COUNT(*) FROM books WHERE genre_id = %s AND (is_archived = 0 OR is_archived IS NULL)"
        cur.execute(query, (genre_id,))
        row = cur.fetchone()
        cnt = row[0] if row else 0
    except Exception:
        try:
            query = "SELECT COUNT(*) FROM books WHERE genre_id = %s"
            cur.execute(query, (genre_id,))
            row = cur.fetchone()
            cnt = row[0] if row else 0
        except Exception:
            cnt = 0
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
    return cnt


def count_books_by_shelf_mark(shelf_id):
    """Return number of non-archived books using this shelf mark."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        query = "SELECT COUNT(*) FROM books WHERE shelf_mark_id = %s AND (is_archived = 0 OR is_archived IS NULL)"
        cur.execute(query, (shelf_id,))
        row = cur.fetchone()
        cnt = row[0] if row else 0
    except Exception:
        try:
            query = "SELECT COUNT(*) FROM books WHERE shelf_mark_id = %s"
            cur.execute(query, (shelf_id,))
            row = cur.fetchone()
            cnt = row[0] if row else 0
        except Exception:
            cnt = 0
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
    return cnt
