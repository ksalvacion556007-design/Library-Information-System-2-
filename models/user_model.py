#models/user_model.py

from database.connection import get_connection


class UserDB:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def _get_user_table_columns(self):
        self.refresh_connection()
        try:
            self.cursor.execute("SHOW COLUMNS FROM users")
            rows = self.cursor.fetchall() or []
            cols = set()
            for r in rows:
                if isinstance(r, dict):
                    name = r.get('Field') or r.get('field') or r.get('COLUMN_NAME')
                else:
                    try:
                        name = r[0]
                    except Exception:
                        name = None
                if name:
                    cols.add(name)
            return cols
        except Exception:
            return set(["id", "name", "email", "password", "role", "is_student",
                        "student_faculty_id", "dept_id", "prog_id", "year_level", "created_at"])

    def get_user_by_email(self, email):
        self.refresh_connection()
        q = "SELECT * FROM users WHERE email = %s"
        self.cursor.execute(q, (email,))
        return self.cursor.fetchone()

    def get_user_by_id(self, user_id):
        self.refresh_connection()
        q = "SELECT * FROM users WHERE id = %s"
        self.cursor.execute(q, (user_id,))
        return self.cursor.fetchone()

    def register_user(self, name, email, password, role, is_student,
                      student_faculty_id=None, dept_id=None, prog_id=None, year_level=None):
        self.refresh_connection()
        cols_present = self._get_user_table_columns()

        cols = ["name", "email", "password", "role"]
        params = [name, email, password, (role or '').strip().lower()]

        self.cursor.execute("SELECT id FROM users WHERE email=%s LIMIT 1", (email,))
        if self.cursor.fetchone():
            raise ValueError(f"A user with email '{email}' already exists.")

        if 'is_student' in cols_present:
            cols.append('is_student')
            params.append(int(bool(is_student)))
        if 'student_faculty_id' in cols_present:
            cols.append('student_faculty_id')
            params.append(student_faculty_id)
        if 'dept_id' in cols_present:
            cols.append('dept_id')
            params.append(dept_id)
        if 'prog_id' in cols_present:
            cols.append('prog_id')
            params.append(prog_id)
        if 'year_level' in cols_present:
            cols.append('year_level')
            params.append(year_level)

        placeholders = ', '.join(['%s'] * len(cols))
        query = f"INSERT INTO users ({', '.join(cols)}) VALUES ({placeholders})"
        self.cursor.execute(query, tuple(params))
        self.conn.commit()
        return True

    def get_user_count(self, role=None):
        self.refresh_connection()
        try:
            if role:
                self.cursor.execute(
                    "SELECT COUNT(*) AS total FROM users "
                    "WHERE (is_archived=0 OR is_archived IS NULL) AND role = %s",
                    (role,)
                )
            else:
                self.cursor.execute(
                    "SELECT COUNT(*) AS total FROM users WHERE is_archived=0 OR is_archived IS NULL"
                )
            row = self.cursor.fetchone()
            return row['total'] if row else 0
        except Exception:
            try:
                if role:
                    self.cursor.execute("SELECT COUNT(*) AS total FROM users WHERE role = %s", (role,))
                else:
                    self.cursor.execute("SELECT COUNT(*) AS total FROM users")
                row = self.cursor.fetchone()
                return row['total'] if row else 0
            except Exception:
                return 0

    def get_all_users(self):
        self.refresh_connection()
        try:
            self.cursor.execute("SELECT * FROM users WHERE is_archived=0 OR is_archived IS NULL ORDER BY id ASC")
            return self.cursor.fetchall() or []
        except Exception:
            try:
                self.cursor.execute("SELECT * FROM users ORDER BY id ASC")
                return self.cursor.fetchall() or []
            except Exception:
                return []

    def edit_user(self, user_id, name, email, role, is_student,
                  student_faculty_id=None, dept_id=None, prog_id=None, year_level=None):
        self.refresh_connection()
        cols_present = self._get_user_table_columns()
        assignments = ["name=%s", "email=%s", "role=%s"]
        params = [name, email, (role or '').strip().lower()]

        if 'is_student' in cols_present:
            assignments.append('is_student=%s')
            params.append(int(bool(is_student)))
        if 'student_faculty_id' in cols_present:
            assignments.append('student_faculty_id=%s')
            params.append(student_faculty_id)
        if 'dept_id' in cols_present:
            assignments.append('dept_id=%s')
            params.append(dept_id)
        if 'prog_id' in cols_present:
            assignments.append('prog_id=%s')
            params.append(prog_id)
        if 'year_level' in cols_present:
            assignments.append('year_level=%s')
            params.append(year_level)

        query = f"UPDATE users SET {', '.join(assignments)} WHERE id=%s"
        params.append(user_id)
        self.cursor.execute(query, tuple(params))
        self.conn.commit()
        return True

    def delete_user(self, user_id):
        self.refresh_connection()
        self.cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
        self.conn.commit()
        return True

    def delete_user_with_relations(self, user_id):
        self.refresh_connection()
        try:
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            self.cursor.execute("DELETE FROM borrow_records WHERE user_id=%s", (user_id,))
            self.cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
            self.cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            self.conn.commit()
            return True
        except Exception:
            self.conn.rollback()
            raise

    def get_users_by_date_range(self, start_date, end_date):
        self.refresh_connection()
        try:
            query = "SELECT * FROM users WHERE DATE(created_at) BETWEEN %s AND %s ORDER BY id ASC"
            self.cursor.execute(query, (start_date, end_date))
            return self.cursor.fetchall() or []
        except Exception:
            return []

    def _ensure_users_archive_table(self):
        self.refresh_connection()
        create_sql = (
            "CREATE TABLE IF NOT EXISTS users_archive ("
            "id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,"
            "original_id INT,"
            "name VARCHAR(255),"
            "email VARCHAR(255),"
            "password VARCHAR(255),"
            "role VARCHAR(255),"
            "is_student INT,"
            "student_faculty_id VARCHAR(255),"
            "dept_id INT,"
            "prog_id INT,"
            "year_level INT,"
            "created_at TIMESTAMP NULL DEFAULT NULL,"
            "archived_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"
            ")"
        )
        self.cursor.execute(create_sql)
        self.conn.commit()

    def archive_user(self, user_id, deleted_by=None):
        self.refresh_connection()
        try:
            self.cursor.execute("SELECT id FROM users WHERE id=%s", (user_id,))
            if not self.cursor.fetchone():
                raise ValueError("User not found")
            if deleted_by is not None:
                q = "UPDATE users SET is_archived=1, archived_at=NOW(), deleted_by=%s WHERE id=%s"
                self.cursor.execute(q, (deleted_by, user_id))
            else:
                q = "UPDATE users SET is_archived=1, archived_at=NOW() WHERE id=%s"
                self.cursor.execute(q, (user_id,))
            self.conn.commit()
            return True
        except Exception:
            try:
                self.conn.rollback()
            except Exception:
                pass
            raise

    def get_archived_users(self):
        self.refresh_connection()
        try:
            self.cursor.execute("SELECT * FROM users WHERE is_archived=1 ORDER BY archived_at DESC, id ASC")
            return self.cursor.fetchall() or []
        except Exception:
            return []

    def restore_user(self, user_id):
        self.refresh_connection()
        try:
            self.cursor.execute("SELECT id FROM users WHERE id=%s AND is_archived=1", (user_id,))
            if not self.cursor.fetchone():
                raise ValueError("Archived record not found")
            q = "UPDATE users SET is_archived=0, archived_at=NULL, deleted_by=NULL WHERE id=%s"
            self.cursor.execute(q, (user_id,))
            self.conn.commit()
            return True
        except Exception:
            try:
                self.conn.rollback()
            except Exception:
                pass
            raise

    def delete_archived_user(self, user_id):
        self.refresh_connection()
        try:
            self.cursor.execute("DELETE FROM users WHERE id=%s AND is_archived=1", (user_id,))
            self.conn.commit()
            return True
        except Exception:
            try:
                self.conn.rollback()
            except Exception:
                pass
            raise

class UserModelDB:
    """Legacy DB-backed model (kept for compatibility)."""
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def _get_user_table_columns(self):
        if getattr(self, '_user_columns', None) is not None:
            return self._user_columns
        try:
            self.refresh_connection()
            self.cursor.execute("SHOW COLUMNS FROM users")
            rows = self.cursor.fetchall() or []
            cols = set()
            for r in rows:
                if isinstance(r, dict):
                    name = r.get('Field') or r.get('field') or r.get('COLUMN_NAME')
                else:
                    try:
                        name = r[0]
                    except Exception:
                        name = None
                if name:
                    cols.add(name)
            self._user_columns = cols
            return cols
        except Exception:
            self._user_columns = set(["id", "name", "email", "password", "role", "is_student",
                                      "student_faculty_id", "dept_id", "prog_id", "year_level", "created_at"])
            return self._user_columns

class UserModel:
    def __init__(self):
        self._db = UserDB()

    def get_user_by_email(self, email):
        row = self._db.get_user_by_email(email)
        return self._normalize_row(row)

    def get_user_by_id(self, user_id):
        row = self._db.get_user_by_id(user_id)
        return self._normalize_row(row)

    def register_user(self, name, email, password, role, is_student,
                      student_faculty_id=None, dept_id=None, prog_id=None, year_level=None):
        return self._db.register_user(name, email, password, role, is_student,
                                      student_faculty_id, dept_id, prog_id, year_level)

    def get_user_count(self, role=None):
        return self._db.get_user_count(role)

    def get_all_users(self):
        rows = self._db.get_all_users()
        return [self._normalize_row(r) for r in (rows or [])]

    def edit_user(self, user_id, name, email, role, is_student,
                  student_faculty_id=None, dept_id=None, prog_id=None, year_level=None):
        return self._db.edit_user(user_id, name, email, role, is_student,
                                  student_faculty_id, dept_id, prog_id, year_level)

    def delete_user(self, user_id):
        return self._db.delete_user(user_id)

    def delete_user_with_relations(self, user_id):
        return self._db.delete_user_with_relations(user_id)

    def get_users_by_date_range(self, start_date: str, end_date: str):
        return [self._normalize_row(r) for r in self._db.get_users_by_date_range(start_date, end_date)]

    def archive_user(self, user_id, deleted_by=None):
        return self._db.archive_user(user_id, deleted_by)

    def get_archived_users(self):
        return self._db.get_archived_users()

    def restore_user(self, user_id):
        return self._db.restore_user(user_id)

    def delete_archived_user(self, user_id):
        return self._db.delete_archived_user(user_id)

    def _normalize_row(self, row):
        if not row or not isinstance(row, dict):
            return row
        try:
            if 'full_name' in row and 'name' not in row:
                try:
                    row['name'] = row.pop('full_name')
                except Exception:
                    row['name'] = row.get('full_name')
            if 'user_full_name' in row and 'name' not in row:
                row['name'] = row.get('user_full_name')
            if 'user_name' in row and 'name' not in row:
                row['name'] = row.get('user_name')
            if 'email' not in row:
                for alt in ('user_email', 'email_address'):
                    if alt in row:
                        row['email'] = row.get(alt)
                        break
            row.setdefault('name', '')
            row.setdefault('email', '')
        except Exception:
            pass
        return row
