#controllers/librarian_BorrowingPopUps_controller.py 

from datetime import datetime, date
from models.librarian_borrowing_model import LibrarianBorrowingModel
from utils.app_signals import app_signals


class BorrowingPopUpsController:
    def __init__(self, model: LibrarianBorrowingModel = None):
        self.model = model if model else LibrarianBorrowingModel()

    def get_available_books(self):
        """Get books with available quantity > 0"""
        try:
            return self.model.get_available_books()
        except Exception as e:
            raise Exception(f"Failed to get available books: {str(e)}")

    def get_all_books(self):
        """Get all books (for edit popup)"""
        try:
            return self.model.get_all_books()
        except Exception as e:
            raise Exception(f"Failed to get books: {str(e)}")

    def get_all_users(self):
        """Get all users (students/faculty)"""
        try:
            return self.model.get_all_users()
        except Exception as e:
            raise Exception(f"Failed to get users: {str(e)}")

    def get_active_borrowed_records(self):
        """Get active borrowed records (for return popup)"""
        try:
            return self.model.get_active_borrowed_records()
        except Exception as e:
            raise Exception(f"Failed to get active records: {str(e)}")

    def get_record_by_id(self, record_id: int):
        """Get a specific borrowing record by ID"""
        try:
            return self.model.get_record_by_id(record_id)
        except Exception as e:
            raise Exception(f"Failed to get record: {str(e)}")

    def create_user(self, name, student_faculty_id=None, role='student', email=None):
        """Create a new user in the DB and return the new user id."""
        try:
            return self.model.create_user(name, student_faculty_id, role, email)
        except Exception as e:
            raise Exception(f"Failed to create user: {str(e)}")

    def create_book(self, title, author=None, quantity=1):
        """Create a new book in the DB and return the new book id."""
        try:
            return self.model.create_book(title, author, quantity)
        except Exception as e:
            raise Exception(f"Failed to create book: {str(e)}")

    def check_user_overdue_books(self, user_id: int) -> int:
        """Check how many overdue books a user has"""
        try:
            return self.model.count_user_overdue_books(user_id)
        except Exception as e:
            return 0

    def record_borrowing(self, user_id: int, book_id: int, borrow_date, due_date) -> bool:
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        if not book_id or book_id <= 0:
            raise ValueError("Invalid book ID")

        if not borrow_date:
            raise ValueError("Borrow date is required")

        if not due_date:
            raise ValueError("Due date is required")

        try:
            active_count = self.model.get_active_borrow_count(book_id)
        except Exception:
            active_count = 0
        MAX_CONCURRENT_BORROWS = 4
        if active_count >= MAX_CONCURRENT_BORROWS:
            raise ValueError(f"This book has reached the maximum of {MAX_CONCURRENT_BORROWS} active borrows")

        if isinstance(borrow_date, str):
            borrow_date = datetime.strptime(borrow_date, '%Y-%m-%d').date()
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()

        if isinstance(borrow_date, datetime):
            borrow_date = borrow_date.date()
        if isinstance(due_date, datetime):
            due_date = due_date.date()

        if due_date <= borrow_date:
            raise ValueError("Due date must be after borrow date")

        book_info = self.model.get_book_availability(book_id)
        if not book_info or book_info.get('available_quantity', 0) <= 0:
            raise ValueError("Book not available for borrowing")

        if not self.model.user_exists(user_id):
            raise ValueError("User ID does not exist in the system")

        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\n[BorrowingPopUpsController.record_borrowing] attempting add user_id={user_id} book_id={book_id} borrow_date={borrow_date} due_date={due_date}\n")
            except Exception:
                pass

            last_id = self.model.add_borrow_record(
                user_id,
                book_id,
                borrow_date,
                due_date,
                status="borrowed"
            )

            if last_id:

                self.model.decrease_book_quantity(book_id)
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\n[BorrowingPopUpsController.record_borrowing] success user_id={user_id} book_id={book_id} id={last_id}\n")
                except Exception:
                    pass
                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass
                return last_id
            return False

        except Exception as e:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\n[BorrowingPopUpsController.record_borrowing] FAILED user_id={user_id} book_id={book_id} error={e}\n")
            except Exception:
                pass
            raise Exception(f"Failed to record borrowing: {str(e)}")


    def record_return(self, record_id: int, return_date) -> tuple[bool, int]:
        if not record_id or record_id <= 0:
            raise ValueError("Invalid record ID")

        if not return_date:
            raise ValueError("Return date is required")

        record = self.model.get_record_by_id(record_id)
        if not record:
            raise ValueError("Record not found")

        if record.get('return_date'):
            raise ValueError("This book has already been returned")

        if isinstance(return_date, str):
            return_date = datetime.strptime(return_date, '%Y-%m-%d').date()

        if isinstance(return_date, datetime):
            return_date = return_date.date()

        borrow_date = record.get('borrow_date')
        if isinstance(borrow_date, str):
            borrow_date = datetime.strptime(borrow_date, '%Y-%m-%d').date()

        if isinstance(borrow_date, datetime):
            borrow_date = borrow_date.date()

        if return_date < borrow_date:
            raise ValueError("Return date cannot be before borrow date")

        due_date = record.get('due_date')
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()

        if isinstance(due_date, datetime):
            due_date = due_date.date()

        is_late = return_date > due_date
        late_days = (return_date - due_date).days if is_late else 0

        try:

            success = self.model.update_borrow_record(
                record_id,
                return_date,
                status="returned"
            )

            if success:

                book_id = record.get('book_id')
                self.model.increase_book_quantity(book_id)
                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass
                return (is_late, late_days)
            return (False, 0)

        except Exception as e:
            raise Exception(f"Failed to record return: {str(e)}")

    def update_borrowing_record(self, record_id: int, user_id: int, book_id: int,
                                borrow_date, due_date, return_date=None) -> bool:

        if not record_id or record_id <= 0:
            raise ValueError("Invalid record ID")

        original_record = self.model.get_record_by_id(record_id)
        if not original_record:
            raise ValueError("Record not found")

        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        if not book_id or book_id <= 0:
            raise ValueError("Invalid book ID")

        if not borrow_date:
            raise ValueError("Borrow date is required")

        if not due_date:
            raise ValueError("Due date is required")

        if isinstance(borrow_date, str):
            borrow_date = datetime.strptime(borrow_date, '%Y-%m-%d').date()
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
        if return_date and isinstance(return_date, str):
            return_date = datetime.strptime(return_date, '%Y-%m-%d').date()

        if isinstance(borrow_date, datetime):
            borrow_date = borrow_date.date()
        if isinstance(due_date, datetime):
            due_date = due_date.date()
        if return_date and isinstance(return_date, datetime):
            return_date = return_date.date()

        if due_date <= borrow_date:
            raise ValueError("Due date must be after borrow date")

        if return_date and return_date < borrow_date:
            raise ValueError("Return date cannot be before borrow date")

        if return_date:
            status = "returned"
        elif date.today() > due_date:
            status = "overdue"
        else:
            status = "borrowed"

        try:

            res = self.model.update_full_record(
                record_id,
                user_id,
                book_id,
                borrow_date,
                due_date,
                return_date,
                status
            )
            try:
                if res:
                    app_signals.book_data_changed.emit()
            except Exception:
                pass
            return res

        except Exception as e:
            raise Exception(f"Failed to update record: {str(e)}")

    def delete_borrowing_record(self, record_id: int) -> bool:
        if not record_id or record_id <= 0:
            raise ValueError("Invalid record ID")

        try:
            res = self.model.delete_borrow_record(record_id)
            try:
                if res:
                    app_signals.book_data_changed.emit()
            except Exception:
                pass
            return res
        except Exception as e:
            raise Exception(f"Failed to delete record: {str(e)}")

    def validate_borrowing_data(self, user_id: int, book_id: int,
                                borrow_date, due_date) -> tuple[bool, str]:

        if not user_id or user_id <= 0:
            return (False, "Invalid user ID")

        if not book_id or book_id <= 0:
            return (False, "Invalid book ID")

        if not borrow_date:
            return (False, "Borrow date is required")

        if not due_date:
            return (False, "Due date is required")

        if isinstance(borrow_date, str):
            try:
                borrow_date = datetime.strptime(borrow_date, '%Y-%m-%d').date()
            except ValueError:
                return (False, "Invalid borrow date format")

        if isinstance(due_date, str):
            try:
                due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
            except ValueError:
                return (False, "Invalid due date format")

        if isinstance(borrow_date, datetime):
            borrow_date = borrow_date.date()
        if isinstance(due_date, datetime):
            due_date = due_date.date()

        if due_date <= borrow_date:
            return (False, "Due date must be after borrow date")

        return (True, "")