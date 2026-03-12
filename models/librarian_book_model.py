from models.book_model import BooksDB


class LibrarianBookModel:
    def __init__(self):
        self._db = BooksDB()

    def add_book(self, title, author, genre_id, shelf_mark_id, quantity):
        return self._db.add_book(title, author, genre_id, shelf_mark_id, quantity)

    def edit_book(self, book_id, title, author, genre_id, shelf_mark_id, quantity):
        return self._db.edit_book(book_id, title, author, genre_id, shelf_mark_id, quantity)

    def delete_book(self, book_id):
        return self._db.delete_book(book_id)

    def is_book_in_use(self, book_id) -> int:
        """Return number of borrow_records referencing this book (0 means safe to delete)."""
        try:
            return int(self._db.count_borrow_records_for_book(book_id) or 0)
        except Exception:
            return 0

    def get_all_books(self):
        return self._db.get_all_books()

    def search_books(self, search_term, genre_id=None):
        return self._db.search_books(search_term, genre_id)

    def get_total_books(self):
        return self._db.get_total_books()

    def get_borrowed_books(self):
        return self._db.get_borrowed_books()

    def get_returned_books(self):
        return self._db.get_returned_books()

    def get_returned_today(self):
        return self._db.get_returned_today()

    def get_overdue_books(self):
        return self._db.get_overdue_books()

    def get_all_genres(self):
        return self._db.get_all_genres()

    def get_all_shelf_marks(self):
        return self._db.get_all_shelf_marks()

    def get_book_by_id(self, book_id):
        return self._db.get_book_by_id(book_id)

    def archive_book(self, book_id, archived_by=None):
        return self._db.archive_book(book_id, archived_by)


LibrarianBookManagementModel = LibrarianBookModel
