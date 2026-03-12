#librarian_BorrowingPopUps_view.py 

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFormLayout, QComboBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from views import style_action_button
from utils.app_signals import app_signals

# ================================================================
# BASE POPUP STYLE
# ================================================================
POPUP_STYLE = """
QDialog { background-color: #f7f9fc; }
QLabel { color: #374151; font-family: Poppins; }
QLineEdit, QComboBox, QDateEdit { 
    border: 1px solid #d1d5db; 
    border-radius: 6px; 
    padding: 8px; 
    font-family: Poppins;
    background-color: white;
}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border: 2px solid #0d6efd; }
QComboBox::drop-down { border: none; }
QPushButton { 
    border: none; 
    border-radius: 6px; 
    padding: 10px 20px;
    font-family: Poppins;
    font-weight: bold;
}
/* Ensure date text (year/month/day) in QDateEdit and calendar popup is visible (black) */
QDateEdit { color: #0b1724; }
QLineEdit, QComboBox, QDateEdit { selection-background-color: #cfe8ff; selection-color: #0b1724; }
QCalendarWidget QWidget { color: black; }
QCalendarWidget QToolButton { color: black; }
QCalendarWidget QSpinBox { color: black; }
QCalendarWidget QAbstractItemView { color: black; }
QCalendarWidget QTableView { color: black; }
QCalendarWidget QHeaderView::section { color: black; }
QCalendarWidget QAbstractItemView::item:selected { color: black; }
"""

# FIXED COMBOBOX DROPDOWN STYLE
COMBOBOX_DROPDOWN_STYLE = """
QComboBox {
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: white;
    min-width: 150px;
}
QComboBox:focus {
    border: 2px solid #0d6efd;
}
QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}
QComboBox QAbstractItemView {
    min-width: 350px;
    padding: 4px;
    background-color: white;
    color: #111827;
    border: 1px solid #d1d5db;
    selection-background-color: #cfe8ff;
    selection-color: #003366;
}
QComboBox QAbstractItemView::item {
    padding: 8px 12px;
    min-height: 32px;
}
QComboBox QAbstractItemView::item:hover {
    background: #e8f4ff;
}
QComboBox QAbstractItemView::item:selected {
    background: #cfe8ff;
    color: #003366;
}
"""


# ================================================================
# RECORD BORROWING POPUP
# ================================================================
class RecordBorrowingPopup(QDialog):
    def __init__(self, available_books, users, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record New Borrowing")
        self.setFixedSize(550, 480)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("➕ Record New Borrowing")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(12)

        # User Selection (Student/Faculty)
        self.user_combo = QComboBox()
        self.user_combo.addItem("-- Select Name --", None)
        self.user_combo.setStyleSheet(COMBOBOX_DROPDOWN_STYLE)
        for user in users:
            uname = user.get('name') or ''
            sfid = user.get('student_faculty_id') or ''
            data_id = user.get('user_id') or user.get('id') or ''
            display_text = f"{sfid} - {uname}" if sfid else f"{data_id} - {uname}"
            self.user_combo.addItem(display_text, data_id)
        form.addRow("Student/Faculty:*", self.user_combo)

        # Book Selection
        self.book_combo = QComboBox()
        self.book_combo.addItem("-- Select Book --", None)
        self.book_combo.setStyleSheet(COMBOBOX_DROPDOWN_STYLE)
        for book in available_books:
            display_text = f"{book['title']} - {book['author']} (Available: {book['quantity']})"
            self.book_combo.addItem(display_text, book['book_id'])
        form.addRow("Book Title:*", self.book_combo)

        # Borrow Date
        self.borrow_date = QDateEdit()
        self.borrow_date.setCalendarPopup(True)
        self.borrow_date.setDate(QDate.currentDate())
        self.borrow_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Borrow Date:*", self.borrow_date)

        # Due Date
        self.due_date = QDateEdit()
        self.due_date.setCalendarPopup(True)
        self.due_date.setDate(QDate.currentDate().addDays(14))  # Default 2 weeks
        self.due_date.setDisplayFormat("yyyy-MM-dd")
        self.due_date.setMinimumDate(QDate.currentDate().addDays(1))
        form.addRow("Due Date:*", self.due_date)

        layout.addLayout(form)

        # Info label
        info = QLabel("* Required fields\nNote: Due date must be after borrow date")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("💾 Record Borrowing")
        try:
            style_action_button(self.save_btn, role='add')
        except Exception:
            self.save_btn.setStyleSheet("background-color: #16a34a; color: white;")
        # Ensure primary action uses green styling for visibility
        try:
            self.save_btn.setStyleSheet("background-color: #16a34a; color: white; border-radius:6px; padding:10px 20px;")
        except Exception:
            pass

        cancel_btn = QPushButton("CANCEL")
        # Grey cancel button to match requested design
        cancel_btn.setStyleSheet("background-color: #6b7280; color: white; border-radius:6px; padding:10px 20px;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # Listen for background cache and populate if needed
        try:
            app_signals.popup_cache_ready.connect(self._on_popup_cache_ready)
        except Exception:
            pass

    def _on_popup_cache_ready(self, available_books, all_books, users, active_records):
        try:
            if users and self.user_combo.count() <= 1:
                for user in users:
                    uname = user.get('name') or ''
                    sfid = user.get('student_faculty_id') or ''
                    data_id = user.get('user_id') or user.get('id') or ''
                    display_text = f"{sfid} - {uname}" if sfid else f"{data_id} - {uname}"
                    self.user_combo.addItem(display_text, data_id)
        except Exception:
            pass

        try:
            if available_books and self.book_combo.count() <= 1:
                for book in available_books:
                    display_text = f"{book.get('title')} - {book.get('author')} (Available: {book.get('quantity')})"
                    self.book_combo.addItem(display_text, book.get('book_id'))
        except Exception:
            pass

    def get_input_data(self):
        return {
            'user_id': self.user_combo.currentData(),
            'book_id': self.book_combo.currentData(),
            'borrow_date': self.borrow_date.date().toString("yyyy-MM-dd"),
            'due_date': self.due_date.date().toString("yyyy-MM-dd")
        }


# ================================================================
# RECORD RETURN POPUP
# ================================================================
class RecordReturnPopup(QDialog):
    def __init__(self, active_records, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Book Return")
        self.setFixedSize(550, 500)
        self.setStyleSheet(POPUP_STYLE)
        self.active_records = active_records

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("↩️ Record Book Return")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #198754;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(12)

        # Select Borrowed Record (show only book title)
        self.record_combo = QComboBox()
        self.record_combo.addItem("-- Select Borrowed Book --", None)
        self.record_combo.setStyleSheet(COMBOBOX_DROPDOWN_STYLE)
        for record in active_records:
            display_text = f"{record.get('title', 'N/A')}"
            self.record_combo.addItem(display_text, record['record_id'])
        self.record_combo.currentIndexChanged.connect(self.update_borrower_details)
        left_label = QLabel("Select Book Record:*")
        left_label.setMinimumWidth(160)
        left_label.setStyleSheet("color: #374151; font-weight: 600;")
        form.addRow(left_label, self.record_combo)

        # Borrower Details (Read-only display) — left labels widened so text is fully visible
        def _make_left_label(text):
            l = QLabel(text)
            l.setMinimumWidth(160)
            l.setStyleSheet("color: #374151; font-weight: 600;")
            return l

        na_style = "color: #6b7280; font-weight: 600;"

        self.borrower_name_label = QLabel("N/A")
        self.borrower_name_label.setStyleSheet(na_style)
        form.addRow(_make_left_label("Borrower Name:"), self.borrower_name_label)

        self.borrower_id_label = QLabel("N/A")
        self.borrower_id_label.setStyleSheet(na_style)
        form.addRow(_make_left_label("Borrower ID:"), self.borrower_id_label)

        self.book_title_label = QLabel("N/A")
        self.book_title_label.setStyleSheet(na_style)
        form.addRow(_make_left_label("Book Title:"), self.book_title_label)

        self.borrow_date_label = QLabel("N/A")
        self.borrow_date_label.setStyleSheet(na_style)
        form.addRow(_make_left_label("Borrow Date:"), self.borrow_date_label)

        self.due_date_label = QLabel("N/A")
        self.due_date_label.setStyleSheet(na_style)
        form.addRow(_make_left_label("Due Date:"), self.due_date_label)

        # Return Date
        self.return_date = QDateEdit()
        self.return_date.setCalendarPopup(True)
        self.return_date.setDate(QDate.currentDate())
        self.return_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Return Date:*", self.return_date)

        layout.addLayout(form)

        # Info label
        info = QLabel("* Required fields\nNote: Return date cannot be before borrow date")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("✓ Record Return")
        try:
            # Use 'update' style for return action (blue) to keep contrast with add
            style_action_button(self.save_btn, role='update')
        except Exception:
            self.save_btn.setStyleSheet("background-color: #198754; color: white;")
        self.save_btn.setEnabled(False)  # Disabled until record is selected

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # listen for async cache ready to populate active records
        try:
            app_signals.popup_cache_ready.connect(self._on_popup_cache_ready)
        except Exception:
            pass

    def _on_popup_cache_ready(self, available_books, all_books, users, active_records):
        try:
            if active_records and self.record_combo.count() <= 1:
                # replace placeholder with actual records
                for record in active_records:
                    display_text = f"{record.get('title', 'N/A')}"
                    self.record_combo.addItem(display_text, record['record_id'])
                # refresh internal list
                try:
                    self.active_records = active_records
                except Exception:
                    pass
        except Exception:
            pass

    def update_borrower_details(self):
        """Update borrower details when a record is selected"""
        record_id = self.record_combo.currentData()

        if not record_id:
            self.borrower_name_label.setText("N/A")
            self.borrower_id_label.setText("N/A")
            self.book_title_label.setText("N/A")
            self.borrow_date_label.setText("N/A")
            self.due_date_label.setText("N/A")
            self.save_btn.setEnabled(False)
            return

        # Find the selected record
        selected_record = next((r for r in self.active_records if r['record_id'] == record_id), None)

        if selected_record:
            self.borrower_name_label.setText(selected_record.get('name') or 'N/A')
            self.borrower_id_label.setText(str(selected_record.get('student_faculty_id') or selected_record.get('user_id', 'N/A')))
            self.book_title_label.setText(selected_record.get('title', 'N/A'))
            self.borrow_date_label.setText(str(selected_record.get('borrow_date', 'N/A')))
            self.due_date_label.setText(str(selected_record.get('due_date', 'N/A')))

            # Set minimum return date to borrow date
            borrow_date = selected_record.get('borrow_date')
            if borrow_date:
                self.return_date.setMinimumDate(QDate.fromString(str(borrow_date), "yyyy-MM-dd"))

            self.save_btn.setEnabled(True)

    def get_input_data(self):
        return {
            'record_id': self.record_combo.currentData(),
            'return_date': self.return_date.date().toString("yyyy-MM-dd")
        }


# ================================================================
# UPDATE BORROWING RECORD POPUP
# ================================================================
class UpdateBorrowingPopup(QDialog):
    def __init__(self, record_data, all_books, users, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Borrowing Record")
        self.setFixedSize(550, 560)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("Edit Borrowing Record")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(12)

        # User Selection
        self.user_combo = QComboBox()
        self.user_combo.addItem("-- Select Name --", None)
        self.user_combo.setStyleSheet(COMBOBOX_DROPDOWN_STYLE)
        current_user_id = record_data.get('user_id')
        # store for later selection when async cache arrives
        self._current_user_id = current_user_id
        for user in users:
            uname = user.get('name') or ''
            sfid = user.get('student_faculty_id') or ''
            data_id = user.get('user_id') or user.get('id') or ''
            display_text = f"{sfid} - {uname}" if sfid else f"{data_id} - {uname}"
            self.user_combo.addItem(display_text, data_id)
        # reliably select the current user by data
        try:
            idx = self.user_combo.findData(current_user_id)
            if idx != -1:
                self.user_combo.setCurrentIndex(idx)
        except Exception:
            pass
        form.addRow("Student/Faculty:*", self.user_combo)

        # Book Selection
        self.book_combo = QComboBox()
        self.book_combo.addItem("-- Select Book --", None)
        self.book_combo.setStyleSheet(COMBOBOX_DROPDOWN_STYLE)
        current_book_id = record_data.get('book_id')
        # store for later selection when async cache arrives
        self._current_book_id = current_book_id
        for book in all_books:
            display_text = f"{book.get('title')} - {book.get('author')}"
            self.book_combo.addItem(display_text, book.get('book_id'))
        # reliably select the current book by data
        try:
            idx = self.book_combo.findData(current_book_id)
            if idx != -1:
                self.book_combo.setCurrentIndex(idx)
        except Exception:
            pass
        form.addRow("Book Title:*", self.book_combo)

        # Borrow Date
        self.borrow_date = QDateEdit()
        self.borrow_date.setCalendarPopup(True)

        # Prefill borrow/due/return dates reliably from date/datetime/str
        def _to_qdate(val):
            if not val:
                return None
            from PyQt6.QtCore import QDate
            from datetime import datetime, date as _date
            try:
                if isinstance(val, QDate):
                    return val
            except Exception:
                pass
            if isinstance(val, datetime):
                return QDate(val.year, val.month, val.day)
            if isinstance(val, _date):
                return QDate(val.year, val.month, val.day)
            if isinstance(val, str):
                s = val.strip()
                if not s or s.lower() == 'none':
                    return None
                # handle ISO and common formats
                try:
                    date_part = s.split('T')[0].split(' ')[0]
                    y, m, d = date_part.split('-')
                    return QDate(int(y), int(m), int(d))
                except Exception:
                    try:
                        dt = datetime.fromisoformat(s)
                        return QDate(dt.year, dt.month, dt.day)
                    except Exception:
                        return None
            return None

        borrow_date_q = _to_qdate(record_data.get('borrow_date'))
        if borrow_date_q:
            self.borrow_date.setDate(borrow_date_q)
        self.borrow_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Borrow Date:*", self.borrow_date)

        # Due Date
        self.due_date = QDateEdit()
        self.due_date.setCalendarPopup(True)
        due_date_q = _to_qdate(record_data.get('due_date'))
        if due_date_q:
            self.due_date.setDate(due_date_q)
        self.due_date.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Due Date:*", self.due_date)

        # Note: Return date is not editable from the Edit dialog per UX decision —
        # it is still shown in the Details view and set via the Return action.

        layout.addLayout(form)

        # Warning label
        warning = QLabel(
            "⚠️ Warning: Editing active borrowed records should be done carefully.\nChanging dates will recalculate the status automatically.")
        warning.setFont(QFont("Poppins", 9))
        warning.setStyleSheet("color: #dc2626; font-style: italic;")
        warning.setWordWrap(True)
        layout.addWidget(warning)

        # Info label
        info = QLabel("* Required fields")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        # Return button (green)
        self.return_btn = QPushButton("Return")
        self.return_btn.setFixedSize(140, 44)
        self.return_btn.setFont(QFont("Poppins", 11, QFont.Weight.DemiBold))
        try:
            style_action_button(self.return_btn, role='update')
        except Exception:
            pass
        try:
            self.return_btn.setStyleSheet("""
                QPushButton { background-color: #16a34a; color: white; border: none; border-radius: 10px; padding: 8px 18px; font-weight: 700; }
                QPushButton:hover { background-color: #15803d; }
            """)
        except Exception:
            pass
        # The Return button is handled by the controller; do not change internal state here.

        # Save/Edit button (blue)
        self.save_btn = QPushButton("Edit")
        self.save_btn.setFixedSize(140, 44)
        self.save_btn.setFont(QFont("Poppins", 11, QFont.Weight.DemiBold))
        try:
            style_action_button(self.save_btn, role='update')
        except Exception:
            pass
        try:
            self.save_btn.setStyleSheet("""
                QPushButton { border: none; border-radius: 10px; padding: 8px 18px; font-weight: 700; }
                QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd); color: white; }
                QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7); }
            """)
        except Exception:
            pass

        # Cancel button (grey)
        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setFixedSize(140, 44)
        cancel_btn.setFont(QFont("Poppins", 11, QFont.Weight.DemiBold))
        cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 10px; padding: 8px 18px; font-weight: 700; }
            QPushButton:hover { background-color: #d1d5db; }
        """)
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.return_btn)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        # Listen for background cache ready and populate if data arrives
        try:
            app_signals.popup_cache_ready.connect(self._on_popup_cache_ready)
        except Exception:
            pass

    # _mark_as_returned removed: return date is set by controller via the record return action.

    def _on_popup_cache_ready(self, available_books, all_books, users, active_records):
        try:
            if users and self.user_combo.count() <= 1:
                for user in users:
                    uname = user.get('name') or ''
                    sfid = user.get('student_faculty_id') or ''
                    data_id = user.get('user_id') or user.get('id') or ''
                    display_text = f"{sfid} - {uname}" if sfid else f"{data_id} - {uname}"
                    self.user_combo.addItem(display_text, data_id)
                try:
                    idx = self.user_combo.findData(self._current_user_id)
                    if idx != -1:
                        self.user_combo.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            pass

        try:
            if all_books and self.book_combo.count() <= 1:
                for book in all_books:
                    display_text = f"{book.get('title')} - {book.get('author')}"
                    self.book_combo.addItem(display_text, book.get('book_id'))
                try:
                    idx = self.book_combo.findData(self._current_book_id)
                    if idx != -1:
                        self.book_combo.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            pass

    def get_input_data(self):
        return {
            'user_id': self.user_combo.currentData(),
            'book_id': self.book_combo.currentData(),
            'borrow_date': self.borrow_date.date().toString("yyyy-MM-dd"),
            'due_date': self.due_date.date().toString("yyyy-MM-dd"),
        }


class BorrowingDetailsPopup(QDialog):
    """Styled details popup for a borrowing record, matching admin popups style."""
    def __init__(self, record_data, parent=None):
        super().__init__(parent)
        self.record = record_data or {}
        self.setWindowTitle("Borrowing Details")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.setModal(True)
        self.setFixedSize(480, 420)
        self.setStyleSheet("background-color: white;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)

        title = QLabel("Borrowing Record Details")
        title.setFont(QFont("Poppins", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #0056b3;")
        main_layout.addWidget(title)
        # add small gap under title for breathing room
        main_layout.addSpacing(8)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setHorizontalSpacing(18)
        form_layout.setVerticalSpacing(12)

        def add_row(label_text, value_text):
            l = QLabel(label_text)
            l.setStyleSheet("font-family: Poppins; font-size: 10pt; color: #333;")
            v = QLabel(str(value_text or "-"))
            v.setStyleSheet("color: #222; font-weight: 600;")
            v.setWordWrap(True)
            form_layout.addRow(l, v)

        def _format_date_only(val):
            """Return only the YYYY-MM-DD portion of a date/datetime/string."""
            if val is None:
                return ''
            s = str(val).strip()
            if not s:
                return ''
            # Drop ISO T time or space-separated time
            if 'T' in s:
                s = s.split('T', 1)[0]
            elif ' ' in s:
                s = s.split(' ', 1)[0]
            return s[:10]

        # Determine whether borrower is student or faculty for proper label
        is_student = False
        try:
            if 'is_student' in self.record:
                is_student = bool(self.record.get('is_student'))
            else:
                _role = str(self.record.get('user_type') or self.record.get('role') or '').lower()
                if 'student' in _role:
                    is_student = True
        except Exception:
            pass

        id_label = "Student ID:" if is_student else "Faculty ID:"
        add_row(id_label, self.record.get('id_display') or self.record.get('user_id'))
        add_row("Name:", self.record.get('name'))
        add_row("Title:", self.record.get('title'))
        add_row("Status:", self.record.get('status'))
        add_row("Borrow Date:", _format_date_only(self.record.get('borrow_date')) or '-')
        add_row("Due Date:", _format_date_only(self.record.get('due_date')) or '-')
        ret = _format_date_only(self.record.get('return_date'))
        add_row("Return Date:", ret or 'N/A')

        main_layout.addLayout(form_layout)
        main_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.addStretch()

        close_btn = QPushButton("Close")
        close_btn.setFixedSize(100, 38)
        close_btn.setStyleSheet("background-color: #6c757d; color: white; border-radius: 6px;")
        close_btn.clicked.connect(self.accept)

        btn_row.addWidget(close_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)
        # Center the dialog over the parent (if provided) using global coordinates
        try:
            if parent is not None:
                center_point = parent.mapToGlobal(parent.rect().center())
                qr = self.frameGeometry()
                qr.moveCenter(center_point)
                self.move(qr.topLeft())
        except Exception:
            pass

    def get_record_id(self):
        return self.record.get('record_id')


# ================================================================
# CONFIRM DELETE POPUP
# ================================================================
class ConfirmDeleteBorrowingPopup(QDialog):
    def __init__(self, record_count=1, parent=None):
        super().__init__(parent)
        # Styled confirm delete dialog (large red title, prominent DELETE button)
        self.setWindowTitle("")
        self.setFixedSize(520, 240)
        self.setStyleSheet(POPUP_STYLE)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(6)

        # Header row: warning icon + title
        header_row = QHBoxLayout()
        header_row.setSpacing(12)
        header_row.addStretch()

        icon_label = QLabel("⚠️")
        icon_label.setFont(QFont("Poppins", 26))
        icon_label.setStyleSheet("color: #f59e0b;")
        icon_label.setFixedWidth(60)
        header_row.addWidget(icon_label)

        title = QLabel("Confirm Delete")
        title.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #dc2626;")
        header_row.addWidget(title)
        header_row.addStretch()
        header_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addLayout(header_row)

        # Info message
        noun = "record" if int(record_count or 0) == 1 else "records"
        info = QLabel(f"Are you sure you want to delete this {noun}?\nThis action cannot be undone.")
        info.setFont(QFont("Poppins", 11))
        info.setStyleSheet("color: #374151;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        main_layout.addWidget(info)

        # Spacer
        main_layout.addStretch()

        # Buttons row: big red DELETE (left) and grey CANCEL (right)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.addStretch()

        delete_btn = QPushButton("DELETE")
        delete_btn.setFixedSize(160, 48)
        delete_btn.setFont(QFont("Poppins", 12, QFont.Weight.Bold))
        delete_btn.setStyleSheet("background-color: #dc2626; color: white; border-radius: 8px;")
        delete_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setFixedSize(140, 48)
        cancel_btn.setFont(QFont("Poppins", 12))
        cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 8px; font-weight: 600; }
            QPushButton:hover { background-color: #d1d5db; }
        """)
        cancel_btn.clicked.connect(self.reject)

        btn_row.addWidget(delete_btn)
        btn_row.addWidget(cancel_btn)
        btn_row.addStretch()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addLayout(btn_row)
        # Styled confirm delete dialog (consistent with Manage Books)
        self.setWindowTitle("")
        self.setFixedSize(520, 240)
        self.setStyleSheet(POPUP_STYLE)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(6)

        # Header row: warning icon + title
        header_row = QHBoxLayout()
        header_row.setSpacing(12)
        header_row.addStretch()

        icon_label = QLabel("⚠️")
        icon_label.setFont(QFont("Poppins", 26))
        icon_label.setStyleSheet("color: #f59e0b;")
        icon_label.setFixedWidth(60)
        header_row.addWidget(icon_label)

        title = QLabel("Confirm Delete")
        title.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        title.setStyleSheet("color: #dc2626;")
        header_row.addWidget(title)
        header_row.addStretch()
        header_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addLayout(header_row)

        # Info message (pluralize noun)
        noun = "record" if int(record_count or 0) == 1 else "records"
        info = QLabel(f"Are you sure you want to delete this {noun}?\nThis action cannot be undone.")
        info.setFont(QFont("Poppins", 11))
        info.setStyleSheet("color: #374151;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        main_layout.addWidget(info)

        # Buttons row: big red DELETE (left) and grey CANCEL (right)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(16)
        btn_row.addStretch()

        delete_btn = QPushButton("DELETE")
        delete_btn.setFixedSize(180, 44)
        delete_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        delete_btn.setStyleSheet("""
            QPushButton { border: none; border-radius: 10px; padding: 10px 24px; font-weight: 800; text-transform: uppercase; }
            QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; }
            QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991b1b); }
        """)
        delete_btn.clicked.connect(self.accept)

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setFixedSize(160, 44)
        cancel_btn.setFont(QFont("Poppins", 11, QFont.Weight.DemiBold))
        cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 10px; padding: 10px 20px; font-weight: 700; }
            QPushButton:hover { background-color: #d1d5db; }
        """)
        cancel_btn.clicked.connect(self.reject)

        btn_row.addWidget(delete_btn)
        btn_row.addWidget(cancel_btn)
        btn_row.addStretch()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addLayout(btn_row)
        # Center the dialog over the parent (if provided) using global coordinates
        try:
            if parent is not None:
                center_point = parent.mapToGlobal(parent.rect().center())
                qr = self.frameGeometry()
                qr.moveCenter(center_point)
                self.move(qr.topLeft())
        except Exception:
            pass

# ================================================================
# END OF FILE
# ================================================================