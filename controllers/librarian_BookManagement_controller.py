#controllers/librarian_BookManagement_controller.py

from models.librarian_book_model import LibrarianBookManagementModel
from views.librarian_BookManagement_view import LibrarianBookManagementView
from views.librarian_BookManagementPopUps_view import (
    AddBookPopup, EditBookPopup
)
from controllers.librarian_BookManagementPopUps_controller import BookManagementPopUpsController
from utils.app_signals import app_signals
from models.transaction_log_model import insert_transaction


class LibrarianBookManagementController:
    def __init__(self, view: LibrarianBookManagementView, dashboard_controller=None):
        self.view = view
        self.model = LibrarianBookManagementModel()
        self.popups_controller = BookManagementPopUpsController(self.model)

        self.dashboard_controller = dashboard_controller

        self._table_selection_connected = False

        self.load_genre_filter()
        self.load_books_table()

        self.connect_signals()

    def _get_actor_user_id(self):
        try:
            dc = getattr(self, "dashboard_controller", None)
            if not dc:
                return None

            for attr in ("user_id", "current_user_id", "logged_in_user_id", "actor_user_id"):
                val = getattr(dc, attr, None)
                if val is not None:
                    try:
                        return int(val)
                    except Exception:
                        pass

            for attr in ("current_user", "logged_in_user", "user", "session_user", "active_user"):
                obj = getattr(dc, attr, None)
                if isinstance(obj, dict):
                    for key in ("id", "user_id", "pk"):
                        val = obj.get(key)
                        if val is not None:
                            try:
                                return int(val)
                            except Exception:
                                pass

            return None
        except Exception:
            return None

    def connect_signals(self):
        """Connect UI signals to controller handlers."""
        try:
            self.view.search_input.textChanged.connect(lambda _: self.search_books())
            self.view.search_input.returnPressed.connect(self.search_books)
        except Exception:
            pass

        try:
            self.view.genre_filter.currentIndexChanged.connect(lambda _: self.search_books())
        except Exception:
            pass

        try:
            self.view.add_book_btn.clicked.connect(self.open_add_book_popup)
        except Exception:
            pass

        try:
            try:
                app_signals.book_data_changed.disconnect(self._on_external_book_data_changed)
            except Exception:
                pass
            app_signals.book_data_changed.connect(self._on_external_book_data_changed)
        except Exception:
            pass
        try:
            try:
                app_signals.archive_data_changed.disconnect(self._on_external_book_data_changed)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self._on_external_book_data_changed)
        except Exception:
            pass

    def _emit_transaction_logged(self):
        try:
            app_signals.transaction_logged.emit({})
        except Exception:
            pass

    def _force_model_connection_refresh(self):
        """If the model maintains a cached DB connection, refresh it (best-effort)."""
        try:
            if hasattr(self.model, "_db") and hasattr(self.model._db, "refresh_connection"):
                self.model._db.refresh_connection()
        except Exception:
            pass

    def _current_filters(self):
        """Read current UI filters safely."""
        term = ""
        genre_id = None
        try:
            term = self.view.search_input.text().strip()
        except Exception:
            term = ""
        try:
            genre_id = self.view.genre_filter.currentData()
        except Exception:
            genre_id = None
        return term, genre_id

    def _apply_buttons(self):
        """After table is rendered, attach per-row action buttons."""
        try:
            for row_idx in range(self.view.row_count()):
                book_id = self.view.get_book_id(row_idx)
                if book_id is None:
                    continue
                self.view.add_action_buttons(
                    row_idx,
                    lambda checked=False, bid=book_id: self.open_edit_book_popup(bid),
                    lambda checked=False, bid=book_id, r=row_idx: self.open_delete_book_popup(bid, r),
                )
        except Exception:
            pass

    def refresh_books(self):
        """Force-refresh DB connection used by the model then reload the table."""
        try:
            self._force_model_connection_refresh()

            term, genre_id = self._current_filters()
            if term or genre_id:
                self.search_books()
            else:
                self.load_books_table()
        except Exception:
            pass

    def _on_manual_refresh(self):
        try:
            self.refresh_books()
        except Exception:
            pass

    def _on_external_book_data_changed(self):
        """Handle external notifications that book data changed (e.g. Archive restore)."""
        try:
            self.refresh_books()
        except Exception:
            pass

    def load_books_table(self):
        """Load books from model and instruct the view to render them."""
        try:
            self._force_model_connection_refresh()

            books = self.model.get_all_books() or []
            self.view.set_books(books)
            self._apply_buttons()
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to load books: {str(e)}")
            except Exception:
                pass

    def load_genre_filter(self):
        """Load genres into the view's filter dropdown."""
        try:
            self._force_model_connection_refresh()
            genres = self.model.get_all_genres() or []
            self.view.set_genre_filter_items(genres)
        except Exception as e:
            try:
                self.view.show_warning("Warning", f"Failed to load genres: {str(e)}")
            except Exception:
                pass

    def search_books(self):
        """Search books by unified term and optional genre."""
        try:
            self._force_model_connection_refresh()

            term, genre_id = self._current_filters()

            if not term and not genre_id:
                self.load_books_table()
                return

            books = self.model.search_books(term, genre_id) or []
            self.view.set_books(books)
            self._apply_buttons()

            if not books:
                try:
                    if term or genre_id:
                        self.view.show_info("No Results", "No books found matching your search criteria.")
                except Exception:
                    pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"Search failed: {str(e)}")
            except Exception:
                pass

    def clear_search(self):
        """Clear search filters and refresh the table."""
        try:
            self.view.title_search_input.clear()
            self.view.author_search_input.clear()
            self.view.genre_filter.setCurrentIndex(0)
        except Exception:
            pass
        self.load_books_table()

    def open_add_book_popup(self):
        """Open popup to add a new book."""
        try:
            self._force_model_connection_refresh()

            genres = self.model.get_all_genres() or []
            shelf_marks = self.model.get_all_shelf_marks() or []

            if not genres:
                try:
                    from database import classification_db
                    genres = classification_db.get_all_genres() or []
                except Exception:
                    pass

            if not genres:
                self.view.show_warning(
                    "No Genres Available",
                    "Please add at least one genre in Book Classification before adding books."
                )
                return

            if not shelf_marks:
                self.view.show_warning(
                    "No Shelf Marks Available",
                    "Please add at least one shelf mark in Book Classification before adding books."
                )
                return

            popup = AddBookPopup(genres, shelf_marks)

            def on_save():
                data = popup.get_input_data()
                try:
                    self.popups_controller.add_book(
                        data["title"],
                        data["author"],
                        data["genre_id"],
                        data["shelf_mark_id"],
                        data["quantity"],
                    )
                    popup.accept()

                    self.refresh_books()

                    try:
                        app_signals.book_data_changed.emit()
                    except Exception:
                        pass
                    try:
                        app_signals.archive_data_changed.emit(True)
                    except Exception:
                        pass
                    try:
                        app_signals.inventory_stats_changed.emit(True)
                    except Exception:
                        pass

                    try:
                        insert_transaction(
                            action_type="CREATE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(data.get("title") or ""),
                            remarks="Added new book",
                            status="Success",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=None
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    self.view.show_info("Success", "Book added successfully!")
                except Exception as e:
                    try:
                        insert_transaction(
                            action_type="CREATE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(data.get("title") or ""),
                            remarks=str(e),
                            status="Failed",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=None
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    self.view.show_error("Error", str(e))

            popup.save_btn.clicked.connect(on_save)
            popup.exec()

        except Exception as e:
            self.view.show_error("Error", f"Failed to open add dialog: {str(e)}")

    def open_edit_book_popup(self, book_id):
        """Open popup to edit an existing book."""
        try:
            self._force_model_connection_refresh()

            book_data = self.model.get_book_by_id(book_id)
            if not book_data:
                self.view.show_warning("Error", "Book not found!")
                return

            genres = self.model.get_all_genres() or []
            shelf_marks = self.model.get_all_shelf_marks() or []

            popup = EditBookPopup(book_data, genres, shelf_marks)

            def on_save_edit():
                data = popup.get_input_data()
                try:
                    self.popups_controller.edit_book(
                        book_id,
                        data["title"],
                        data["author"],
                        data["genre_id"],
                        data["shelf_mark_id"],
                        data["quantity"],
                    )
                    popup.accept()

                    self.refresh_books()

                    try:
                        app_signals.book_data_changed.emit()
                    except Exception:
                        pass
                        
                    try:
                        insert_transaction(
                            action_type="UPDATE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(data.get("title") or ""),
                            remarks="Updated book",
                            status="Success",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=int(book_id)
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    self.view.show_info("Success", "Book updated successfully!")
                except Exception as e:
                    try:
                        insert_transaction(
                            action_type="UPDATE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(data.get("title") or ""),
                            remarks=str(e),
                            status="Failed",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=int(book_id)
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    self.view.show_error("Error", str(e))

            popup.save_btn.clicked.connect(on_save_edit)
            popup.exec()

        except Exception as e:
            self.view.show_error("Error", f"Failed to open edit dialog: {str(e)}")

    def open_delete_book_popup(self, book_id, row_idx):
        """Open confirmation popup to delete a book (archive)."""
        try:
            book_title = self.view.get_book_title(row_idx)

            try:
                used_count = self.model.is_book_in_use(book_id)
            except Exception:
                used_count = 0

            if used_count and used_count > 0:
                self.view.show_warning(
                    "Restricted",
                    f"This book is referenced in {used_count} borrowing record(s) and cannot be deleted."
                )
                return

            if self.view.confirm_delete(book_title):
                try:
                    self.popups_controller.delete_book(book_id)

                    self.refresh_books()

                    try:
                        app_signals.book_data_changed.emit()
                    except Exception:
                        pass

                    try:
                        insert_transaction(
                            action_type="ARCHIVE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(book_title or ""),
                            remarks="Archived book",
                            status="Success",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=int(book_id)
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    self.view.show_info("Success", "Book archived successfully!")
                except Exception as e:
                    msg = str(e)

                    try:
                        insert_transaction(
                            action_type="ARCHIVE",
                            module="Book Management",
                            user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_label=str(book_title or ""),
                            remarks=msg,
                            status="Failed",
                            actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                            target_table="books",
                            target_record_id=int(book_id)
                        )
                    except Exception:
                        pass
                    self._emit_transaction_logged()

                    if "foreign key constraint fails" in msg.lower() or "1451" in msg:
                        self.view.show_warning(
                            "Cannot Delete",
                            "This book is currently borrowed or has active records and cannot be deleted."
                        )
                    else:
                        self.view.show_error("Error", msg)
        except Exception as e:
            self.view.show_error("Error", f"Failed to delete book: {str(e)}")