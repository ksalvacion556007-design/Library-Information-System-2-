#controllers/student_faculty_borrowing_controller.py

from models.student_faculty_borrowing_model import StudentFacultyBorrowingModel
from views.student_faculty_borrowing_view import StudentFacultyBorrowingView
from utils.app_signals import app_signals


class StudentFacultyBorrowingController:
    def __init__(self, view: StudentFacultyBorrowingView, user_id: int):
        self.view = view
        self.user_id = user_id
        self.model = StudentFacultyBorrowingModel()

        self.load_borrow_records()

        self.view.status_filter.currentIndexChanged.connect(self.on_filter_change)

        self.view.date_from.dateChanged.connect(self.on_filter_change)
        self.view.date_to.dateChanged.connect(self.on_filter_change)

        try:
            try:
                app_signals.book_data_changed.disconnect(self.load_borrow_records)
            except Exception:
                pass
            app_signals.book_data_changed.connect(self.load_borrow_records)
        except Exception:
            pass

    def load_borrow_records(self):
        """Load and display all borrow records for the user"""
        try:
            records = self.model.get_user_borrow_records(self.user_id)
            self.view.set_borrow_records(records)
        except Exception as e:
            print(f"Error loading borrow records: {e}")

    def on_filter_change(self):
        """Handle filter changes (status and date range)"""
        try:
            status = self.view.status_filter.currentData()
            date_from = self.view.date_from.date().toString("yyyy-MM-dd")
            date_to = self.view.date_to.date().toString("yyyy-MM-dd")

            if status is None:
                records = self.model.filter_by_date(self.user_id, date_from, date_to)
            else:
                try:
                    records = self.model.filter_by_date(self.user_id, date_from, date_to)
                except Exception:
                    records = self.model.get_user_borrow_records(self.user_id)

                term = str(status).lower() if status is not None else ''
                if term:
                    filtered = []
                    for r in (records or []):
                        st = (r.get('status') or '')
                        if term in str(st).lower():
                            filtered.append(r)
                    records = filtered

            self.view.set_borrow_records(records)
        except Exception as e:
            print(f"Error filtering borrow records: {e}")