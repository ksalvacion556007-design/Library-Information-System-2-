from database.connection import get_connection
from datetime import date


def add_borrow_record(user_id, book_id, borrow_date, due_date, status="borrowed"):
    conn = get_connection()
    cur = conn.cursor()
    query = """INSERT INTO borrow_records (user_id, book_id, borrow_date, due_date, status) 
               VALUES (%s, %s, %s, %s, %s)"""
    cur.execute(query, (user_id, book_id, borrow_date, due_date, status))
    conn.commit()
    try:
        with open('error_log.txt', 'a', encoding='utf-8') as _f:
            _f.write('\n[borrowing.add_borrow_record] inserted user_id=%s book_id=%s borrow_date=%s due_date=%s status=%s\n' % (str(user_id), str(book_id), str(borrow_date), str(due_date), str(status)))
    except Exception:
        pass
    last = cur.lastrowid
    cur.close()
    conn.close()
    return last


def update_borrow_record(record_id, return_date, status="returned"):
    conn = get_connection()
    cur = conn.cursor()
    query = """UPDATE borrow_records 
               SET return_date=%s, status=%s 
               WHERE id=%s"""
    cur.execute(query, (return_date, status, record_id))
    conn.commit()
    cur.close()
    conn.close()
    return True


def update_full_record(record_id, user_id, book_id, borrow_date, due_date, return_date, status):
    conn = get_connection()
    cur = conn.cursor()
    query = """UPDATE borrow_records 
               SET user_id=%s, book_id=%s, borrow_date=%s, due_date=%s, return_date=%s, status=%s 
               WHERE id=%s"""
    cur.execute(query, (user_id, book_id, borrow_date, due_date, return_date, status, record_id))
    conn.commit()
    cur.close()
    conn.close()
    return True


def delete_borrow_record(record_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        try:
            query = "UPDATE borrow_records SET is_archived=1, archived_at=NOW() WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
            cur.execute(query, (record_id,))
            conn.commit()
            if cur.rowcount > 0:
                cur.close()
                conn.close()
                return True
        except Exception:
            query = "UPDATE borrow_records SET is_archived=1, archived_at=NOW(), deleted_by=NULL WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
            cur.execute(query, (record_id,))
            conn.commit()
            if cur.rowcount > 0:
                cur.close()
                conn.close()
                return True
    except Exception:
        pass

    query = "DELETE FROM borrow_records WHERE id=%s"
    cur.execute(query, (record_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True


def get_all_borrow_records():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT
                   br.id AS record_id,
                   br.user_id AS user_id,
                   br.book_id AS book_id,
                   br.borrow_date,
                   br.due_date,
                   br.return_date,
                   br.status,
                   COALESCE(u.student_faculty_id, CAST(u.id AS CHAR)) AS id_display,
                   COALESCE(u.name, CONCAT('User ', u.id)) AS name,
                   COALESCE(u.email, '') AS email,
                   COALESCE(u.role, '') AS role,
                   COALESCE(b.title, CONCAT('Book ', br.book_id)) AS title,
                   COALESCE(b.author, '') AS author
               FROM borrow_records br
               LEFT JOIN users u ON br.user_id = u.id
               LEFT JOIN books b ON br.book_id = b.id
               WHERE (br.is_archived = 0 OR br.is_archived IS NULL)
               ORDER BY br.id DESC"""
    cur.execute(query)
    results = cur.fetchall()
    try:
        with open('error_log.txt', 'a', encoding='utf-8') as _f:
            _f.write('\n[borrowing.get_all_borrow_records] fetched_count=%s\n' % (str(len(results) if results is not None else 0)))
            if results:
                try:
                    top = results[0]
                    _f.write('[top_record] id=%s user_id=%s book_id=%s borrow_date=%s status=%s\n' % (str(top.get('record_id')), str(top.get('user_id')), str(top.get('book_id')), str(top.get('borrow_date')), str(top.get('status'))))
                except Exception:
                    pass
    except Exception:
        pass
    cur.close()
    conn.close()
    return results


def get_borrow_records_by_date_range(from_date, to_date):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT
                   br.id AS record_id,
                   br.user_id AS user_id,
                   br.book_id AS book_id,
                   br.borrow_date,
                   br.due_date,
                   br.return_date,
                   br.status,
                   COALESCE(u.student_faculty_id, CAST(u.id AS CHAR)) AS id_display,
                   COALESCE(u.name, CONCAT('User ', u.id)) AS name,
                   COALESCE(u.email, '') AS email,
                   COALESCE(u.role, '') AS role,
                   COALESCE(b.title, CONCAT('Book ', br.book_id)) AS title,
                   COALESCE(b.author, '') AS author
               FROM borrow_records br
               LEFT JOIN users u ON br.user_id = u.id
               LEFT JOIN books b ON br.book_id = b.id
               WHERE (br.is_archived = 0 OR br.is_archived IS NULL)
                 AND DATE(br.borrow_date) >= %s
                 AND DATE(br.borrow_date) <= %s
               ORDER BY br.id DESC"""
    try:
        cur.execute(query, (from_date, to_date))
        results = cur.fetchall()
    except Exception:
        results = []
    cur.close()
    conn.close()
    return results


def get_record_by_id(record_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT
                   br.id AS record_id,
                   br.user_id AS user_id,
                   br.book_id AS book_id,
                   br.borrow_date,
                   br.due_date,
                   br.return_date,
                   br.status,
                   COALESCE(u.student_faculty_id, CAST(u.id AS CHAR)) AS id_display,
                   COALESCE(u.name, CONCAT('User ', u.id)) AS name,
                   COALESCE(u.email, '') AS email,
                   COALESCE(u.role, '') AS role,
                   COALESCE(b.title, CONCAT('Book ', br.book_id)) AS title,
                   COALESCE(b.author, '') AS author
               FROM borrow_records br
               LEFT JOIN users u ON br.user_id = u.id
               LEFT JOIN books b ON br.book_id = b.id
               WHERE br.id = %s
                 AND (br.is_archived = 0 OR br.is_archived IS NULL)"""
    cur.execute(query, (record_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def get_available_books():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT id AS book_id, title, author, quantity 
               FROM books 
               WHERE quantity > 0 
               ORDER BY title"""
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_active_borrow_count(book_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = "SELECT COUNT(*) AS cnt FROM borrow_records WHERE book_id = %s AND return_date IS NULL AND (is_archived = 0 OR is_archived IS NULL)"
    cur.execute(query, (book_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    try:
        return int(row.get('cnt', 0)) if isinstance(row, dict) else int(row[0])
    except Exception:
        return 0


def get_all_books():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT id AS book_id, title, author, quantity 
               FROM books 
               ORDER BY title"""
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def create_book(title, author=None, quantity=1):
    conn = get_connection()
    cur = conn.cursor()
    query = "INSERT INTO books (title, author, quantity) VALUES (%s, %s, %s)"
    cur.execute(query, (title, author, quantity))
    conn.commit()
    last = cur.lastrowid
    cur.close()
    conn.close()
    return last


def get_all_users():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT 
                   id AS user_id,
                   COALESCE(name, CONCAT('User ', id)) AS name,
                   COALESCE(role, '') AS role,
                   COALESCE(student_faculty_id, '') AS student_faculty_id
               FROM users
               WHERE role IN ('student', 'faculty')
               ORDER BY COALESCE(name, '')"""
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def create_user(name, student_faculty_id=None, role='student', email=None):
    conn = get_connection()
    cur = conn.cursor()
    query = "INSERT INTO users (name, role, student_faculty_id, email) VALUES (%s, %s, %s, %s)"
    cur.execute(query, (name, role, student_faculty_id, email))
    conn.commit()
    last = cur.lastrowid
    cur.close()
    conn.close()
    return last


def get_active_borrowed_records():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT
                   br.id AS record_id,
                   br.user_id AS user_id,
                   br.book_id AS book_id,
                   br.borrow_date,
                   br.due_date,
                   COALESCE(u.student_faculty_id, CAST(u.id AS CHAR)) AS id_display,
                   COALESCE(u.name, CONCAT('User ', u.id)) AS name,
                   COALESCE(u.email, '') AS email,
                   COALESCE(u.role, '') AS role,
                   COALESCE(b.title, CONCAT('Book ', br.book_id)) AS title
               FROM borrow_records br
               LEFT JOIN users u ON br.user_id = u.id
               LEFT JOIN books b ON br.book_id = b.id
               WHERE br.return_date IS NULL
                 AND (br.is_archived = 0 OR br.is_archived IS NULL)
               ORDER BY br.borrow_date DESC"""
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_book_availability(book_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """SELECT id AS book_id, title, quantity as available_quantity 
               FROM books 
               WHERE id = %s"""
    cur.execute(query, (book_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def user_exists(user_id):
    conn = get_connection()
    cur = conn.cursor()
    query = "SELECT id FROM users WHERE id = %s"
    cur.execute(query, (user_id,))
    res = cur.fetchone()
    cur.close()
    conn.close()
    return res is not None


def count_user_overdue_books(user_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    today = date.today()
    query = """SELECT COUNT(*) as overdue_count 
               FROM borrow_records 
               WHERE user_id = %s 
               AND return_date IS NULL 
               AND due_date < %s"""
    cur.execute(query, (user_id, today))
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result['overdue_count'] if result else 0


def decrease_book_quantity(book_id):
    conn = get_connection()
    cur = conn.cursor()
    query = "UPDATE books SET quantity = quantity - 1 WHERE id = %s AND quantity > 0"
    cur.execute(query, (book_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True


def increase_book_quantity(book_id):
    conn = get_connection()
    cur = conn.cursor()
    query = "UPDATE books SET quantity = quantity + 1 WHERE id = %s"
    cur.execute(query, (book_id,))
    conn.commit()
    cur.close()
    conn.close()
    return True
