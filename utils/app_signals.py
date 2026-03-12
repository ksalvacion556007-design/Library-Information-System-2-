from PyQt6.QtCore import QObject, pyqtSignal


class AppSignals(QObject):
    """Centralized application signals used across controllers/views.

    - `user_list_changed` is emitted when users are added/edited/deleted.
    """

    user_list_changed = pyqtSignal()
    # emitted when book data or borrowing records change
    book_data_changed = pyqtSignal()
    # Emitted when user data (add/edit/delete) changes
    user_data_changed = pyqtSignal(object)
    # Emitted when borrowing actions occur (borrow/return/delete)
    borrowing_data_changed = pyqtSignal(object)
    # Emitted when inventory-level stats change (available/borrowed/returned counts)
    inventory_stats_changed = pyqtSignal(object)
    # emitted when background prefetch has prepared popup cache lists
    # args: available_books, all_books, users, active_records
    popup_cache_ready = pyqtSignal(object, object, object, object)
    # request to show the login screen (e.g., after logout)
    show_login = pyqtSignal()
    # Emitted when a transaction log row is created (or attempted).
    # Payload: dict with keys matching the Reports view row format.
    transaction_logged = pyqtSignal(object)
    archive_data_changed = pyqtSignal(object)


# Single shared instance
app_signals = AppSignals()

