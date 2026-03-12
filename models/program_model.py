
from models.programs_model import ProgramsDB


class ProgramModelDB:
    """Compatibility wrapper for programs repository."""
    def __init__(self):
        self._db = ProgramsDB()

    def getAllPrograms(self):
        return self._db.get_all_programs()

    def getProgramsByDepartment(self, dept_id: int):
        return self._db.get_programs_by_department(dept_id)
