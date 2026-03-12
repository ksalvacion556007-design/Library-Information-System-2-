#controllers/librarian_dashboard_controller.py 


from views.librarian_dashboard_view import LibrarianDashboardView, RoundedIcon
from views.librarian_Reports_view import LibrarianReportsView
from views.librarian_BookClassification_view import LibrarianBookClassificationView
from views.librarian_BookManagement_view import LibrarianBookManagementView
from views.librarian_Borrowing_view import LibrarianBorrowingView
from controllers.librarian_BookClassification_controller import LibrarianBookClassificationController
from controllers.librarian_BookManagement_controller import LibrarianBookManagementController
from controllers.librarian_Borrowing_controller import LibrarianBorrowingController
from controllers.lib_Archive_controller import LibArchiveController
from models.librarian_book_model import LibrarianBookModel
from models.user_model import UserModel
from controllers.logout_popup_controller import LogoutPopupController
from controllers.librarian_Reports_controller import LibrarianReportsController
from utils.app_signals import app_signals


class LibrarianDashboardController:
    def __init__(self, user_data: dict | None = None):
        self.user_data = user_data or {}
        self.user_data = user_data or {}

        self.book_model = LibrarianBookModel()
        self.user_model = UserModel()

        try:
            self.dashboard_view = LibrarianDashboardView(self.user_data)
            try:
                self.dashboard_view.build_sidebar()
            except Exception:
                pass
        except Exception:
            self.dashboard_view = LibrarianDashboardView(self.user_data)

        try:
            try:
                self.dashboard_view.setWindowTitle("Librarian Dashboard")
            except Exception:
                pass
            try:
                self.dashboard_view.setMinimumSize(1200, 700)
            except Exception:
                pass
            try:
                self.dashboard_view.showMaximized()
            except Exception:
                pass
        except Exception:
            pass

        try:
            self.stacked_widget = self.dashboard_view.stacked_widget
        except Exception:

            self.stacked_widget = self.dashboard_view

        self.book_classifications_view = LibrarianBookClassificationView()
        self.book_classifications_controller = LibrarianBookClassificationController(
            self.book_classifications_view,
            dashboard_controller=self
        )

        self.manage_books_view = LibrarianBookManagementView()
        self.manage_books_controller = LibrarianBookManagementController(
            self.manage_books_view,
            dashboard_controller=self
        )

        self.borrowing_view = LibrarianBorrowingView()
        self.borrowing_controller = LibrarianBorrowingController(self.borrowing_view, dashboard_controller=self)

        try:
            self.dashboard_view.add_page(self.book_classifications_view)
        except Exception:
            try:
                self.stacked_widget.addWidget(self.book_classifications_view)
            except Exception:
                pass
        try:
            self.dashboard_view.add_page(self.manage_books_view)
        except Exception:
            try:
                self.stacked_widget.addWidget(self.manage_books_view)
            except Exception:
                pass
        try:
            self.dashboard_view.add_page(self.borrowing_view)
        except Exception:
            try:
                self.stacked_widget.addWidget(self.borrowing_view)
            except Exception:
                pass

        try:
            if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                try:
                    self.dashboard_view.schedule_sync(lambda: self.borrowing_controller.reload_records_now(), delay_ms=500)
                except Exception:
                    try:
                        self.borrowing_controller.reload_records_now()
                    except Exception:
                        pass
            else:
                try:
                    self.borrowing_controller.reload_records_now()
                except Exception:
                    pass
        except Exception:
            try:
                self.borrowing_controller.reload_records_now()
            except Exception:
                pass

        self.librarian_reports_view = LibrarianReportsView()
        self.librarian_reports_controller = LibrarianReportsController(self.book_model, self.librarian_reports_view, dashboard_controller=self)
        try:
            self.dashboard_view.add_page(self.librarian_reports_view)
        except Exception:
            try:
                self.stacked_widget.addWidget(self.librarian_reports_view)
            except Exception:
                pass

        try:
            self.lib_archive_controller = LibArchiveController(dashboard_controller=self)
            self.lib_archive_view = self.lib_archive_controller.view
            try:
                self.dashboard_view.add_page(self.lib_archive_view)
            except Exception:
                try:
                    self.stacked_widget.addWidget(self.lib_archive_view)
                except Exception:
                    pass
        except Exception:
            self.lib_archive_controller = None
            self.lib_archive_view = None

        try:
            self.dashboard_view.connect_sidebar_buttons(self)
        except Exception:
            pass

        try:
            try:
                self.dashboard_view.install_card_handlers(self._on_card_clicked)
            except Exception:
                pass
        except Exception:
            pass

        try:
            try:
                app_signals.book_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.book_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.borrowing_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.borrowing_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.inventory_stats_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.inventory_stats_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.user_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.user_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.transaction_logged.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.transaction_logged.connect(self._on_realtime_update)
        except Exception:
            pass

        self.show_dashboard()

    def show(self):
        try:
            v = getattr(self, 'dashboard_view', None)
            if v is not None:
                try:
                    v.showMaximized()
                except Exception:
                    try:
                        v.show()
                    except Exception:
                        pass
                try:
                    v.raise_()
                    v.activateWindow()
                except Exception:
                    pass
                return
        except Exception:
            pass
        return

    def _connect_all_buttons(self):
        pass

    def _on_card_clicked(self, role):
        """Handler invoked by view when a stat card is clicked."""
        try:
            if getattr(self, 'dashboard_view', None):
                try:
                    if hasattr(self.dashboard_view, 'show_stat_report'):
                        try:
                            self.dashboard_view.show_stat_report(role)
                            return
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass
            try:
                if hasattr(self, 'show_stat_report'):
                    try:
                        self.show_stat_report(role)
                    except Exception:
                        pass
            except Exception:
                pass

    def eventFilter(self, watched, event):
        try:
            return False
        except Exception:
            return False
    def show_dashboard(self):
        """Show Dashboard View"""
        try:
            self.stacked_widget.setCurrentWidget(self.dashboard_view.right_container)
        except Exception:
            try:
                self.stacked_widget.setCurrentWidget(self.dashboard_view)
            except Exception:
                pass
        try:
            self.dashboard_view.highlight_menu_button(self.dashboard_view.dashboard_btn)
        except Exception:
            pass
        self.update_dashboard_stats()

    def show_book_classifications(self):
        """Show Book Classifications View"""
        self.stacked_widget.setCurrentWidget(self.book_classifications_view)
        try:
            self.dashboard_view.highlight_menu_button(self.dashboard_view.manage_book_classifications_btn)
        except Exception:
            pass

        try:
            if getattr(self, 'book_classifications_controller', None):
                try:
                    self.book_classifications_controller.load_genres_table()
                except Exception:
                    pass
                try:
                    self.book_classifications_controller.load_shelf_marks_table()
                except Exception:
                    pass
        except Exception:
            pass

    def show_manage_books(self):
        """Show Manage Books View"""
        self.stacked_widget.setCurrentWidget(self.manage_books_view)
        try:
            self.dashboard_view.highlight_menu_button(self.dashboard_view.manage_books_btn)
        except Exception:
            pass

        try:
            if getattr(self, 'manage_books_controller', None):
                try:
                    if hasattr(self.manage_books_controller, 'refresh_books'):
                        self.manage_books_controller.refresh_books()
                    else:
                        self.manage_books_controller.load_books_table()
                except Exception:
                    pass
        except Exception:
            pass

    def show_borrowing_records(self):
        """Show Borrowing Records View"""
        self.stacked_widget.setCurrentWidget(self.borrowing_view)
        try:
            self.dashboard_view.highlight_menu_button(self.dashboard_view.borrowing_records_btn)
        except Exception:
            pass

        try:
            if getattr(self, 'borrowing_controller', None):
                try:
                    self.borrowing_controller.load_records()
                except Exception:
                    pass
        except Exception:
            pass

    def show_reports(self):
        """Show Reports View for librarian"""
        try:
            try:
                self.librarian_reports_controller.set_data()
            except Exception:
                pass
            self.stacked_widget.setCurrentWidget(self.librarian_reports_view)
            try:
                self.dashboard_view.highlight_menu_button(self.dashboard_view.reports_btn)
            except Exception:
                pass
        except Exception as e:
            print(f"Error showing reports: {e}")

    def show_archive(self):
        """Show unified Archive page for librarian"""
        try:
            if getattr(self, 'lib_archive_view', None) is None and getattr(self, 'lib_archive_controller', None) is None:
                try:
                    self.lib_archive_controller = LibArchiveController(dashboard_controller=self)
                    self.lib_archive_view = self.lib_archive_controller.view
                    try:
                        self.dashboard_view.add_page(self.lib_archive_view)
                    except Exception:
                        try:
                            self.stacked_widget.addWidget(self.lib_archive_view)
                        except Exception:
                            pass
                except Exception:
                    self.lib_archive_controller = None
                    self.lib_archive_view = None

            if getattr(self, 'lib_archive_view', None) is not None:
                try:
                    if getattr(self, 'lib_archive_controller', None):
                        try:
                            self.lib_archive_controller.load_archives()
                        except Exception:
                            pass
                except Exception:
                    pass

                self.stacked_widget.setCurrentWidget(self.lib_archive_view)
                try:
                    self.dashboard_view.highlight_menu_button(self.dashboard_view.archive_btn)
                except Exception:
                    pass
        except Exception as e:
            print(f"Error showing archive: {e}")

    def on_logout(self):
        """Show logout confirmation popup and close window on confirm."""
        try:
            prev = getattr(self.dashboard_view, '_active_button', None)
            try:
                try:
                    self.dashboard_view.highlight_menu_button(self.dashboard_view.logout_btn)
                except Exception:
                    pass
            except Exception:
                pass

            parent_win = None
            try:
                parent_win = self.window()
            except Exception:
                parent_win = None

            popup = LogoutPopupController(parent_window=parent_win, user=self.user_data)
            confirmed = popup.show()
            if not confirmed:
                try:
                    if prev is not None:
                        try:
                            self.dashboard_view.highlight_menu_button(prev)
                        except Exception:
                            pass
                except Exception:
                    pass
            else:
                pass
        except Exception as e:
            print(f"Error during logout: {e}")

    def update_dashboard_stats(self):
        """Refresh dashboard statistics"""
        try:
            from models.librarian_borrowing_model import LibrarianBorrowingModel
            borrowing_model = LibrarianBorrowingModel()
        except Exception:
            borrowing_model = None

        try:
            rc = getattr(self, 'librarian_reports_controller', None)
            if rc:
                try:
                    rc.set_data()
                except Exception:
                    pass
                try:
                    available_books = int(getattr(rc, '_sum_available', 0) or 0)
                    borrowed_books = int(getattr(rc, '_sum_borrowed', 0) or 0)
                    returned_books = int(getattr(rc, '_sum_returned', 0) or 0)
                    try:
                        self.dashboard_view.update_stats(available_books, borrowed_books, returned_books)
                    except Exception:
                        try:
                            self.dashboard_view.update_stats(available_books, borrowed_books, returned_books,
                                                             librarians=0, students=0, faculties=0)
                        except Exception:
                            pass
                    return
                except Exception:

                    pass
        except Exception:
            pass

        try:
            if borrowing_model:
                try:
                    avail_rows = borrowing_model.get_available_books()
                    available_books = len(avail_rows) if avail_rows is not None else 0
                except Exception:
                    total_books = self.book_model.get_total_books() or 0
                    borrowed_books_tmp = self.book_model.get_borrowed_books() or 0
                    available_books = max(0, int(total_books) - int(borrowed_books_tmp))
            else:
                total_books = self.book_model.get_total_books() or 0
                borrowed_books_tmp = self.book_model.get_borrowed_books() or 0
                available_books = max(0, int(total_books) - int(borrowed_books_tmp))
        except Exception:
            available_books = 0

        try:
            borrowed_books = self.book_model.get_borrowed_books()
            if borrowed_books is None and borrowing_model:
                borrowed_books = borrowing_model.get_active_borrowed_records()
                borrowed_books = len(borrowed_books) if isinstance(borrowed_books, list) else int(borrowed_books or 0)
        except Exception:
            try:
                if borrowing_model:
                    borrowed_books = borrowing_model.get_active_borrowed_records()
                    borrowed_books = len(borrowed_books) if isinstance(borrowed_books, list) else int(borrowed_books or 0)
                else:
                    borrowed_books = 0
            except Exception:
                borrowed_books = 0

        try:
            returned_books = self.book_model.get_returned_books()
            if returned_books is None and borrowing_model:
                all_rec = borrowing_model.get_all_borrow_records()
                returned_books = len([r for r in (all_rec or []) if (r.get('status') or '').lower() == 'returned'])
        except Exception:
            try:
                if borrowing_model:
                    all_rec = borrowing_model.get_all_borrow_records()
                    returned_books = len([r for r in (all_rec or []) if (r.get('status') or '').lower() == 'returned'])
                else:
                    returned_books = 0
            except Exception:
                returned_books = 0

        try:
            librarians = self.user_model.get_user_count('librarian') or 0
        except Exception:
            librarians = 0
        try:
            students = self.user_model.get_user_count('student') or 0
        except Exception:
            students = 0
        try:
            faculties = self.user_model.get_user_count('faculty') or 0
        except Exception:
            faculties = 0

        try:
            try:
                self.dashboard_view.update_stats(available_books, borrowed_books, returned_books,
                                                 librarians=librarians, students=students, faculties=faculties)
            except Exception:
                self.dashboard_view.update_stats(available_books, borrowed_books, returned_books)
        except Exception as e:
            print(f"Error updating dashboard stats: {e}")

    def _on_book_data_changed(self):
        try:
            if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                try:
                    self.dashboard_view.schedule_sync(lambda: self.update_dashboard_stats(), delay_ms=150)
                except Exception:
                    try:
                        self.update_dashboard_stats()
                    except Exception:
                        pass
            else:
                try:
                    self.update_dashboard_stats()
                except Exception:
                    pass
        except Exception:
            try:
                self.update_dashboard_stats()
            except Exception:
                pass

        try:
            if hasattr(self, 'librarian_reports_controller') and self.librarian_reports_controller:
                try:
                    if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                        try:
                            self.dashboard_view.schedule_sync(lambda: self.librarian_reports_controller.set_data(), delay_ms=180)
                        except Exception:
                            try:
                                self.librarian_reports_controller.set_data()
                            except Exception:
                                pass
                    else:
                        try:
                            self.librarian_reports_controller.set_data()
                        except Exception:
                            pass
                except Exception:
                    try:
                        self.librarian_reports_controller.set_data()
                    except Exception:
                        pass
        except Exception:
            pass

        try:
            try:
                if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                    try:
                        self.dashboard_view.schedule_sync(lambda: getattr(self, 'manage_books_controller', None) and self.manage_books_controller.load_books_table(), delay_ms=160)
                    except Exception:
                        try:
                            if getattr(self, 'manage_books_controller', None):
                                self.manage_books_controller.load_books_table()
                        except Exception:
                            pass
                else:
                    try:
                        if getattr(self, 'manage_books_controller', None):
                            self.manage_books_controller.load_books_table()
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                    try:
                        self.dashboard_view.schedule_sync(lambda: getattr(self, 'book_classifications_controller', None) and self.book_classifications_controller.load_genres_table(), delay_ms=160)
                    except Exception:
                        try:
                            if getattr(self, 'book_classifications_controller', None):
                                self.book_classifications_controller.load_genres_table()
                        except Exception:
                            pass
                else:
                    try:
                        if getattr(self, 'book_classifications_controller', None):
                            self.book_classifications_controller.load_genres_table()
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                    try:
                        self.dashboard_view.schedule_sync(lambda: getattr(self, 'borrowing_controller', None) and self.borrowing_controller.load_records(), delay_ms=160)
                    except Exception:
                        try:
                            if getattr(self, 'borrowing_controller', None):
                                self.borrowing_controller.load_records()
                        except Exception:
                            pass
                else:
                    try:
                        if getattr(self, 'borrowing_controller', None):
                            self.borrowing_controller.load_records()
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass
    def _on_realtime_update(self, _=None):
        """Unified handler for realtime signals to refresh dashboard stats and reports."""
        try:
            try:
                if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                    try:
                        self.dashboard_view.schedule_sync(lambda: self.update_dashboard_stats(), delay_ms=120)
                    except Exception:
                        try:
                            self.update_dashboard_stats()
                        except Exception:
                            pass
                else:
                    try:
                        self.update_dashboard_stats()
                    except Exception:
                        pass
            except Exception:
                try:
                    self.update_dashboard_stats()
                except Exception:
                    pass
            try:
                if hasattr(self, 'librarian_reports_controller') and self.librarian_reports_controller:
                    try:
                        if hasattr(self, 'dashboard_view') and hasattr(self.dashboard_view, 'schedule_sync'):
                            try:
                                self.dashboard_view.schedule_sync(lambda: self.librarian_reports_controller.set_data(), delay_ms=160)
                            except Exception:
                                try:
                                    self.librarian_reports_controller.set_data()
                                except Exception:
                                    pass
                        else:
                            try:
                                self.librarian_reports_controller.set_data()
                            except Exception:
                                pass
                    except Exception:
                        try:
                            self.librarian_reports_controller.set_data()
                        except Exception:
                            pass
            except Exception:
                pass
        except Exception:
            pass