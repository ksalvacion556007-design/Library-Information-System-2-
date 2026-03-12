from database.connection import get_connection


class DepartmentsDB:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def get_all_departments(self):
        self.refresh_connection()
        self.cursor.execute("SELECT * FROM departments")
        return self.cursor.fetchall()


class DepartmentModelDB:
    """Compatibility wrapper exposing `getAllDepartments()` used by controllers."""
    def __init__(self):
        self._db = DepartmentsDB()

    def getAllDepartments(self):
        return self._db.get_all_departments()
