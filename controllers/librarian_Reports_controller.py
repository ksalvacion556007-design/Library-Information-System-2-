#controllers/librarian_Reports_controller.py

from controllers.lib_transaction_logger_controller import LibTransactionLoggerController


class LibrarianReportsController:
    def __init__(self, book_model=None, view=None, dashboard_controller=None):
        self._real = LibTransactionLoggerController(
            dashboard_controller=dashboard_controller,
            view=view
        )
        self.view = self._real.view

        try:
            if getattr(self.view, 'school_year_combo', None) is not None:
                try:
                    self.view.school_year_combo.currentIndexChanged.connect(lambda _=None: self._on_school_year_changed())
                except Exception:
                    pass
                try:
                    self._on_school_year_changed()
                except Exception:
                    pass
        except Exception:
            pass
    def set_data(self):
        try:
            if getattr(self._real, '_load_summary', None):
                return self._real._load_summary()
        except Exception:
            pass

    def __getattr__(self, name):
        try:
            return getattr(self._real, name)
        except Exception:
            raise AttributeError(name)
