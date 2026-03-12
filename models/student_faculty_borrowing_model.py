from models.student_borrowing_model import StudentBorrowingDB


class StudentFacultyBorrowingModel:
    def __init__(self):
        self._db = StudentBorrowingDB()

    def get_user_borrow_records(self, user_id):
        return self._db.get_user_borrow_records(user_id)

    def filter_by_status(self, user_id, status):
        return self._db.filter_by_status(user_id, status)

    def filter_by_date(self, user_id, start_date, end_date):
        return self._db.filter_by_date(user_id, start_date, end_date)

    def filter_by_status_and_date(self, user_id, status, start_date, end_date):
        return self._db.filter_by_status_and_date(user_id, status, start_date, end_date)
