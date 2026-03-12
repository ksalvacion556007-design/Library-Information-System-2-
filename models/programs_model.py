from database.connection import get_connection


class ProgramsDB:
    def __init__(self):
        self.conn = get_connection()
        self.cursor = self.conn.cursor(dictionary=True)

    def refresh_connection(self):
        try:
            self.conn.ping(reconnect=True)
        except Exception:
            self.conn = get_connection()
            self.cursor = self.conn.cursor(dictionary=True)

    def get_all_programs(self):
        self.refresh_connection()
        self.cursor.execute("SELECT * FROM programs")
        return self.cursor.fetchall()

    def get_programs_by_department(self, dept_id: int):
        self.refresh_connection()
        candidates = ['dept_id', 'department_id', 'department']
        for col in candidates:
            try:
                q = f"SELECT * FROM programs WHERE {col} = %s"
                self.cursor.execute(q, (dept_id,))
                return self.cursor.fetchall() or []
            except Exception:
                try:
                    self.refresh_connection()
                except Exception:
                    pass
                continue
        try:
            return self.get_all_programs() or []
        except Exception:
            return []


class ProgramModelDB:
    def __init__(self):
        self._db = ProgramsDB()

    def getAllPrograms(self):
        return self._db.get_all_programs()

    def getProgramsByDepartment(self, dept_id: int):
        return self._db.get_programs_by_department(dept_id)
