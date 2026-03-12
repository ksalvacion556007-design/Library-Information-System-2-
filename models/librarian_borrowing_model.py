#models/librarian_borrowing_model.py 

from datetime import date
import models.borrowing_model as borrowing_db


class LibrarianBorrowingModel:
    def __init__(self):
        pass

    def add_borrow_record(self, user_id, book_id, borrow_date, due_date, status="borrowed"):
        """Add a new borrowing record"""
        return borrowing_db.add_borrow_record(user_id, book_id, borrow_date, due_date, status)

    def update_borrow_record(self, record_id, return_date, status="returned"):
        """Update a borrow record when book is returned"""
        return borrowing_db.update_borrow_record(record_id, return_date, status)

    def update_full_record(self, record_id, user_id, book_id, borrow_date, due_date, return_date, status):
        """Update all fields of a borrowing record"""
        return borrowing_db.update_full_record(record_id, user_id, book_id, borrow_date, due_date, return_date, status)

    def delete_borrow_record(self, record_id):
        """Delete a borrow record"""
        return borrowing_db.delete_borrow_record(record_id)

    def get_all_borrow_records(self):
        """Retrieve all borrow records with user and book details"""
        results = borrowing_db.get_all_borrow_records() or []
        complete_results = []
        for record in results:
            complete_record = dict(record or {})
            if not complete_record.get('record_id'):
                complete_record['record_id'] = complete_record.get('id', '')
            if not complete_record.get('user_id'):
                complete_record['user_id'] = ''
            if not complete_record.get('book_id'):
                complete_record['book_id'] = ''
            if not complete_record.get('name') or str(complete_record.get('name')).strip() == '':
                user_id = complete_record.get('user_id', '')
                complete_record['name'] = f"User {user_id}" if user_id else 'Unknown User'
            if not complete_record.get('title') or str(complete_record.get('title')).strip() == '':
                book_id = complete_record.get('book_id', '')
                complete_record['title'] = f"Book {book_id}" if book_id else 'Unknown Book'
            if not complete_record.get('status') or complete_record.get('status') not in ['borrowed', 'returned', 'overdue']:
                return_date = complete_record.get('return_date')
                due_date = complete_record.get('due_date')
                if return_date:
                    complete_record['status'] = 'returned'
                elif due_date:
                    try:
                        from datetime import datetime
                        due = datetime.strptime(str(due_date)[:10], '%Y-%m-%d').date()
                        if due < date.today():
                            complete_record['status'] = 'overdue'
                        else:
                            complete_record['status'] = 'borrowed'
                    except Exception:
                        complete_record['status'] = 'borrowed'
                else:
                    complete_record['status'] = 'borrowed'
            if not complete_record.get('id_display'):
                complete_record['id_display'] = str(complete_record.get('user_id', ''))
            complete_results.append(complete_record)
        return complete_results

    def get_borrow_records_by_date_range(self, from_date: str, to_date: str):
        try:
            results = borrowing_db.get_borrow_records_by_date_range(from_date, to_date) or []
        except Exception:
            results = []

        complete_results = []
        for record in results:
            complete_record = dict(record or {})
            if not complete_record.get('record_id'):
                complete_record['record_id'] = complete_record.get('id', '')
            if not complete_record.get('user_id'):
                complete_record['user_id'] = ''
            if not complete_record.get('book_id'):
                complete_record['book_id'] = ''
            if not complete_record.get('name') or str(complete_record.get('name')).strip() == '':
                user_id = complete_record.get('user_id', '')
                complete_record['name'] = f"User {user_id}" if user_id else 'Unknown User'
            if not complete_record.get('title') or str(complete_record.get('title')).strip() == '':
                book_id = complete_record.get('book_id', '')
                complete_record['title'] = f"Book {book_id}" if book_id else 'Unknown Book'
            if not complete_record.get('status') or complete_record.get('status') not in ['borrowed', 'returned', 'overdue']:
                return_date = complete_record.get('return_date')
                due_date = complete_record.get('due_date')
                if return_date:
                    complete_record['status'] = 'returned'
                elif due_date:
                    try:
                        from datetime import datetime
                        due = datetime.strptime(str(due_date)[:10], '%Y-%m-%d').date()
                        from datetime import date as _date
                        if due < _date.today():
                            complete_record['status'] = 'overdue'
                        else:
                            complete_record['status'] = 'borrowed'
                    except Exception:
                        complete_record['status'] = 'borrowed'
                else:
                    complete_record['status'] = 'borrowed'
            if not complete_record.get('id_display'):
                complete_record['id_display'] = str(complete_record.get('user_id', ''))
            complete_results.append(complete_record)
        return complete_results

    def get_record_by_id(self, record_id):
        """Get a specific borrowing record by ID"""
        record = borrowing_db.get_record_by_id(record_id)
        if record:
            complete_record = dict(record)
            if not complete_record.get('name') or str(complete_record.get('name')).strip() == '':
                user_id = complete_record.get('user_id', '')
                complete_record['name'] = f"User {user_id}" if user_id else 'Unknown User'
            if not complete_record.get('title') or str(complete_record.get('title')).strip() == '':
                book_id = complete_record.get('book_id', '')
                complete_record['title'] = f"Book {book_id}" if book_id else 'Unknown Book'
            if not complete_record.get('status') or complete_record.get('status') not in ['borrowed', 'returned', 'overdue']:
                return_date = complete_record.get('return_date')
                due_date = complete_record.get('due_date')
                if return_date:
                    complete_record['status'] = 'returned'
                elif due_date:
                    try:
                        from datetime import datetime
                        due = datetime.strptime(str(due_date)[:10], '%Y-%m-%d').date()
                        if due < date.today():
                            complete_record['status'] = 'overdue'
                        else:
                            complete_record['status'] = 'borrowed'
                    except Exception:
                        complete_record['status'] = 'borrowed'
                else:
                    complete_record['status'] = 'borrowed'
            return complete_record
        return None

    def date_only(self, val):
        if val is None:
            return ''
        try:
            from datetime import datetime, date
            if isinstance(val, date) and not isinstance(val, datetime):
                return val.isoformat()
            if isinstance(val, datetime):
                return val.date().isoformat()
            s = str(val).strip()
            if not s:
                return ''
            if 'T' in s:
                s = s.split('T', 1)[0]
            elif ' ' in s:
                s = s.split(' ', 1)[0]
            s = s[:10]
            try:
                datetime.strptime(s, '%Y-%m-%d')
                return s
            except Exception:
                return ''
        except Exception:
            return ''

    def compute_status(self, record):
        """Compute canonical status ('borrowed'|'returned'|'overdue') from dates in record."""
        try:
            return_date = record.get('return_date')
            due_date = record.get('due_date')
            if return_date:
                return 'returned'
            if due_date:
                from datetime import datetime
                try:
                    due = datetime.strptime(str(due_date)[:10], '%Y-%m-%d').date()
                    if due < date.today():
                        return 'overdue'
                    return 'borrowed'
                except Exception:
                    return 'borrowed'
            return 'borrowed'
        except Exception:
            return 'borrowed'

    def prepare_csv_rows(self, records):
        fieldnames = ['ID', 'Name', 'Title', 'Status', 'Borrow Date', 'Due Date', 'Return Date']
        rows = []
        for r in records or []:
            id_val = r.get('student_faculty_id') or r.get('id_display') or r.get('user_id') or r.get('id') or ''
            name = r.get('name') or ''
            title = r.get('title') or ''
            status = r.get('status') or self.compute_status(r)
            borrow_date = self.date_only(r.get('borrow_date') or '')
            due_date = self.date_only(r.get('due_date') or '')
            return_date = self.date_only(r.get('return_date') or '')
            rows.append({
                'ID': id_val,
                'Name': name,
                'Title': title,
                'Status': status,
                'Borrow Date': borrow_date,
                'Due Date': due_date,
                'Return Date': return_date,
            })
        return rows, fieldnames

    def filter_records(self, records, query: str = '', status: str = ''):
        if not records:
            return []
        q = (query or '').strip().lower()
        s = (status or '').strip().lower()

        def matches(r: dict):
            if not r:
                return False
            if s and s != 'all':
                if str(r.get('status') or '').lower() != s:
                    return False
            if not q:
                return True
            for key in ('name', 'title', 'id_display', 'status'):
                val = str(r.get(key) or '').lower()
                if q in val:
                    return True
            if q in str(r.get('record_id') or '').lower():
                return True
            return False

        return [r for r in records if matches(r)]

    def update_local_record(self, records, record_id, updates: dict):
        """Update a local (in-memory) record with `updates` and return new list."""
        if not records:
            return records
        new = []
        found = False
        for r in records:
            rid = str(r.get('record_id') or r.get('id_display') or r.get('student_faculty_id') or '')
            if rid == str(record_id):
                rec = dict(r)
                for k, v in (updates or {}).items():
                    rec[k] = v if v is not None else rec.get(k)
                # ensure status recalculated
                rec['status'] = self.compute_status(rec)
                new.append(rec)
                found = True
            else:
                new.append(r)
        return new

    def mark_local_return(self, records, record_id, return_date=None):
        """Mark an in-memory record as returned and return new list."""
        if not records:
            return records
        rd = return_date or date.today().isoformat()
        new = []
        for r in records:
            rid = str(r.get('record_id') or r.get('id_display') or r.get('student_faculty_id') or '')
            if rid == str(record_id):
                rec = dict(r)
                rec['return_date'] = rd
                rec['status'] = self.compute_status(rec)
                new.append(rec)
            else:
                new.append(r)
        return new

    def delete_local_record(self, records, record_id):
        """Return a new list with the specified in-memory record removed."""
        if not records:
            return records
        return [r for r in records if str(r.get('record_id') or r.get('id_display') or r.get('student_faculty_id') or '') != str(record_id)]

    def find_local_record(self, records, record_id):
        """Find a local/in-memory record by id and return it, or None."""
        if not records:
            return None
        for r in records:
            if str(r.get('record_id') or '') == str(record_id) or str(r.get('id_display') or '') == str(record_id) or str(r.get('student_faculty_id') or '') == str(record_id):
                return r
        return None

    def get_available_books(self):
        """Get books with available quantity > 0"""
        return borrowing_db.get_available_books()

    def get_active_borrow_count(self, book_id):
        """Return how many active (not returned) borrow records exist for a book."""
        return borrowing_db.get_active_borrow_count(book_id)

    def get_all_books(self):
        """Get all books (for edit popup)"""
        return borrowing_db.get_all_books()

    def create_book(self, title, author=None, quantity=1):
        """Create a new book and return its id."""
        return borrowing_db.create_book(title, author, quantity)

    def get_all_users(self):
        """Get all users (students/faculty)"""
        return borrowing_db.get_all_users()

    def create_user(self, name, student_faculty_id=None, role='student', email=None):
        """Create a new user and return its id."""
        return borrowing_db.create_user(name, student_faculty_id, role, email)

    def get_active_borrowed_records(self):
        """Get active borrowed records (not returned)"""
        return borrowing_db.get_active_borrowed_records()

    def get_book_availability(self, book_id):
        """Check if a book is available"""
        return borrowing_db.get_book_availability(book_id)

    def user_exists(self, user_id):
        """Check if a user exists in the system"""
        return borrowing_db.user_exists(user_id)

    def count_user_overdue_books(self, user_id):
        """Count how many overdue books a user has"""
        return borrowing_db.count_user_overdue_books(user_id)

    def decrease_book_quantity(self, book_id):
        """Decrease book quantity by 1 when borrowed"""
        return borrowing_db.decrease_book_quantity(book_id)

    def increase_book_quantity(self, book_id):
        """Increase book quantity by 1 when returned"""
        return borrowing_db.increase_book_quantity(book_id)