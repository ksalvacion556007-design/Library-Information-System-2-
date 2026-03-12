#controllers/student_faculty_repository_controller.py 

from models.student_faculty_repository_model import StudentFacultyRepositoryModel
from views.student_faculty_repository_view import StudentFacultyRepositoryView
from views.student_faculty_borrowing_view import StudentFacultyBorrowingView
from controllers.student_faculty_borrowing_controller import StudentFacultyBorrowingController
from controllers.logout_popup_controller import LogoutPopupController


class StudentFacultyRepositoryController:
    def __init__(self, view: StudentFacultyRepositoryView):
        self.view = view
        self.model = StudentFacultyRepositoryModel()

        self._borrow_view = None
        self._borrow_controller = None
        self._borrow_page = None

        self.load_genres()
        self.load_books_table()

        self.view.search_input.textChanged.connect(self.on_search_or_filter)

        self.view.genre_filter.currentIndexChanged.connect(self.on_search_or_filter)

        try:
            self.view.repo_btn.clicked.connect(self.show_repository)
            self.view.borrowing_btn.clicked.connect(self.show_borrowing)
            self.view.logout_btn.clicked.connect(self.on_logout)
        except Exception:
            pass

    def _get_user_id(self):
        ud = getattr(self.view, 'user_data', {}) or {}
        return ud.get('id') or ud.get('user_id') or ud.get('uid') or 0

    def show_borrowing(self):
        """Swap the content area to the Borrowing page (create on demand)."""
        try:
            if self._borrow_page is not None:
                self.view.content_stack.setCurrentWidget(self._borrow_page)
                return

            borrow_view = StudentFacultyBorrowingView(parent=None)
            user_id = self._get_user_id()
            self._borrow_controller = StudentFacultyBorrowingController(borrow_view, user_id)
            self._borrow_view = borrow_view
            self._borrow_page = borrow_view.content_widget

            try:
                borrow_view.repo_btn.clicked.connect(self.show_repository)
                borrow_view.borrowing_btn.clicked.connect(self.show_borrowing)
                borrow_view.logout_btn.clicked.connect(self.on_logout)
            except Exception:
                pass

            self.view.content_stack.addWidget(self._borrow_page)
            self.view.content_stack.setCurrentWidget(self._borrow_page)

            try:
                self.view.repo_btn.setChecked(False)
                self.view.borrowing_btn.setChecked(True)
            except Exception:
                pass
        except Exception as e:
            print(f"Error showing borrowing page: {e}")

    def on_logout(self):
        """Show logout confirmation popup and handle result."""
        try:
            try:
                self.view.logout_btn.setChecked(True)
            except Exception:
                pass

            parent_win = None
            try:
                parent_win = self.view.window()
            except Exception:
                parent_win = None

            popup = LogoutPopupController(parent_window=parent_win, user=getattr(self.view, 'user_data', {}))
            confirmed = popup.show()
            if not confirmed:
                try:
                    self.view.logout_btn.setChecked(False)
                except Exception:
                    pass
            else:
                pass
        except Exception as e:
            print(f"Error during logout: {e}")

    def show_repository(self):
        """Switch back to the repository page."""
        try:
            self.view.content_stack.setCurrentWidget(self.view.repo_page)
        except Exception as e:
            print(f"Error restoring repository page: {e}")
        try:
            self.view.repo_btn.setChecked(True)
            self.view.borrowing_btn.setChecked(False)
        except Exception:
            pass

    def load_genres(self):
        """Load all genres into the filter dropdown"""
        try:
            genres = self.model.get_all_genres()
            try:
                self.view.populate_genre_filter(genres)
            except Exception:
                gf = getattr(self.view, 'genre_filter', None)
                if gf is not None:
                    gf.clear()
                    gf.addItem('All Genres', None)
                    for g in genres or []:
                        gf.addItem(g.get('genre_name', ''), g.get('id'))
        except Exception as e:
            print(f"Error loading genres: {e}")

    def load_books_table(self):
        """Load and display all books in the table"""
        try:
            books = self.model.get_all_books()
            self.view.set_books(books)
        except Exception as e:
            print(f"Error loading books: {e}")

    def on_search_or_filter(self):
        """Handle search input and genre filter changes"""
        try:
            search_term = self.view.search_input.text().strip()
            genre_id = self.view.genre_filter.currentData()

            if not search_term and genre_id is None:
                books = self.model.get_all_books()

            elif not search_term and genre_id is not None:
                books = self.model.filter_books_by_genre(genre_id)

            else:
                books = self.model.search_books(search_term, genre_id)

            self.view.set_books(books)
        except Exception as e:
            print(f"Error searching/filtering books: {e}")