#student_faculty_borrowing_view.py

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame,
    QComboBox, QDateEdit, QButtonGroup
)
from PyQt6.QtCore import Qt, QDate
from datetime import datetime, date
from PyQt6.QtGui import QFont, QPixmap, QFontMetrics
from views.librarian_dashboard_view import RoundedIcon
from PyQt6.QtWidgets import QHeaderView, QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor
from views import style_combobox


class StudentFacultyBorrowingView(QWidget):
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data or {}
        self.setStyleSheet("background-color: #f7f9fc; font-family: Poppins, Arial;")

        # Root layout: sidebar + content
        self.root_layout = QHBoxLayout(self)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        # ---------------- Sidebar ----------------
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("background-color: #e0e5ef;")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(12)

        # Profile (icon, name, email) - match other views
        self.profile_icon = RoundedIcon(radius=12)
        try:
            self.profile_icon.setPixmap(QPixmap("Picture1.png"))
            self.profile_icon.setScaledContents(True)
        except Exception:
            pass
        self.profile_icon.setFixedSize(50, 50)
        sidebar_layout.addWidget(self.profile_icon, alignment=Qt.AlignmentFlag.AlignHCenter)

        full_name = self.user_data.get('name', 'User')
        fm_name = QFontMetrics(QFont("Poppins", 10))
        elided_name = fm_name.elidedText(full_name, Qt.TextElideMode.ElideRight, 160)
        label_name = QLabel(elided_name)
        label_name.setFont(QFont("Poppins", 10))
        label_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_name.setStyleSheet("color: #1f2937;")
        label_name.setToolTip(full_name)
        label_name.setMaximumWidth(160)
        sidebar_layout.addWidget(label_name)

        full_email = self.user_data.get('email', 'user@example.com')
        fm_email = QFontMetrics(QFont("Poppins", 8))
        elided_email = fm_email.elidedText(full_email, Qt.TextElideMode.ElideRight, 160)
        label_email = QLabel(elided_email)
        label_email.setFont(QFont("Poppins", 8))
        label_email.setStyleSheet("color: #6b7280;")
        label_email.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_email.setToolTip(full_email)
        label_email.setMaximumWidth(160)
        sidebar_layout.addWidget(label_email)

        sidebar_layout.addSpacing(30)

        # Menu buttons (similar to other views)
        self.repo_btn = QPushButton("Book Repository")
        self.borrowing_btn = QPushButton("Borrowing Records")
        self.logout_btn = QPushButton("Logout")
        # Use a button group for exclusive selection and uniform styles
        self.menu_group = QButtonGroup(self)
        self.menu_group.setExclusive(True)

        for btn in (self.repo_btn, self.borrowing_btn, self.logout_btn):
            btn.setFont(QFont("Poppins", 10))
            btn.setFixedHeight(44)
            btn.setCheckable(True)
            # Use neutral nav style for all menu buttons; checked state uses blue gradient
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e0e5ef;
                    color: #111827;
                    border: none;
                    border-radius: 8px;
                    text-align: left;
                    padding-left: 15px;
                }
                QPushButton:hover:!checked { background-color: #c0c9e0; }
                QPushButton:checked {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd);
                    color: white;
                    font-weight: 700;
                }
                QPushButton:checked:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7);
                    color: white;
                    font-weight: 700;
                }
            """)
            sidebar_layout.addWidget(btn)
            self.menu_group.addButton(btn)

        # default active - Borrowing Records is active on this page
        try:
            self.borrowing_btn.setChecked(True)
        except Exception:
            pass

        sidebar_layout.addStretch()

        # Content area (holds the existing UI)
        self.content_widget = QWidget()
        self.main_layout = QVBoxLayout(self.content_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        self.root_layout.addWidget(self.sidebar)
        self.root_layout.addWidget(self.content_widget, stretch=1)

        # Header (icon + blue title)
        header = QLabel("📋 Borrowing Records")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)
        header.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        header.setStyleSheet("color: #0d6efd;")
        self.main_layout.addWidget(header)

        # Filter Row
        filter_row = QHBoxLayout()
        filter_row.setSpacing(10)

        # Status Filter
        status_label = QLabel("Status")
        status_label.setFont(QFont("Poppins", 10))
        status_label.setStyleSheet("color: #374151;")

        self.status_filter = QComboBox()
        self.status_filter.addItem("All Status", None)
        self.status_filter.addItem("Borrowed", "borrowed")
        self.status_filter.addItem("Returned", "returned")
        self.status_filter.addItem("Overdue", "overdue")
        self.status_filter.setFixedHeight(36)
        self.status_filter.setFont(QFont("Poppins", 10))
        self.status_filter.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0 12px;
                color: #111827;
                min-width: 150px;
            }
            QComboBox:focus {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                border: 1px solid #d1d5db;
                selection-background-color: #e0eaff;
                selection-color: #111827;
            }
        """)
        try:
            style_combobox(self.status_filter)
        except Exception:
            pass

        # Date Range Filter
        date_label = QLabel("Date")
        date_label.setFont(QFont("Poppins", 10))
        date_label.setStyleSheet("color: #374151;")

        from_label = QLabel("From:")
        from_label.setFont(QFont("Poppins", 9))
        from_label.setStyleSheet("color: #6b7280;")

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        try:
            self.date_from.setCursor(Qt.CursorShape.PointingHandCursor)
            self.date_from.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        except Exception:
            pass
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        self.date_from.setFixedHeight(36)
        self.date_from.setFont(QFont("Poppins", 10))
        self.date_from.setStyleSheet("""
            QDateEdit {
                background-color: white;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0 12px;
                color: #111827;
            }
            QDateEdit:focus {
                border: 2px solid #0d6efd;
            }
        """)

        to_label = QLabel("To:")
        to_label.setFont(QFont("Poppins", 9))
        to_label.setStyleSheet("color: #6b7280;")

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        try:
            self.date_to.setCursor(Qt.CursorShape.PointingHandCursor)
            self.date_to.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        except Exception:
            pass
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setFixedHeight(36)
        self.date_to.setFont(QFont("Poppins", 10))
        self.date_to.setStyleSheet("""
            QDateEdit {
                background-color: white;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0 12px;
                color: #111827;
            }
            QDateEdit:focus {
                border: 2px solid #0d6efd;
            }
        """)

        filter_row.addWidget(status_label)
        filter_row.addWidget(self.status_filter)
        filter_row.addSpacing(20)
        filter_row.addWidget(date_label)
        filter_row.addWidget(from_label)
        filter_row.addWidget(self.date_from)
        filter_row.addWidget(to_label)
        filter_row.addWidget(self.date_to)
        filter_row.addStretch()

        self.main_layout.addLayout(filter_row)

        # Wire filter changes to refresh the table
        try:
            self.status_filter.currentIndexChanged.connect(lambda _: self._on_filter_changed())
            self.date_from.dateChanged.connect(lambda _: self._on_filter_changed())
            self.date_to.dateChanged.connect(lambda _: self._on_filter_changed())
        except Exception:
            pass

        # Borrowing Records table
        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        # Card style + subtle shadow
        table_frame.setStyleSheet("background-color: white; border: 1px solid #e5e7eb; border-radius: 12px;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 36))
        table_frame.setGraphicsEffect(shadow)

        # remove internal Record ID column - show only user-facing columns
        self.borrowing_table = QTableWidget(0, 4)
        self.borrowing_table.setHorizontalHeaderLabels(["Book Title", "Borrow Date", "Due Date", "Status"])
        self.borrowing_table.setSelectionBehavior(self.borrowing_table.SelectionBehavior.SelectRows)
        self.borrowing_table.setSelectionMode(self.borrowing_table.SelectionMode.SingleSelection)
        self.borrowing_table.setStyleSheet("""
            QTableWidget { background-color: white; alternate-background-color: #f7f9fc; border: none; gridline-color: #edf0f5; }
            QTableWidget::item { color: #000000; padding: 6px 4px; }
            QHeaderView::section { 
                background-color: #f3f4f6;
                color: #374151;
                border: none;
                border-bottom: 1px solid #e5e7eb;
                padding: 8px;
                font: 11pt "Poppins";
            }
        """)
        # Disable alternating row colors and remove selection highlighting
        self.borrowing_table.setAlternatingRowColors(False)
        try:
            self.borrowing_table.setSelectionMode(self.borrowing_table.SelectionMode.NoSelection)
        except Exception:
            pass
        self.borrowing_table.setShowGrid(True)
        self.borrowing_table.verticalHeader().setVisible(False)

        header_view = self.borrowing_table.horizontalHeader()
        header_view.setStretchLastSection(True)
        header_view.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        # Book Title | Borrow Date | Due Date | Status
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Book Title
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Borrow Date
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Due Date
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Status

        self.borrowing_table.setEditTriggers(self.borrowing_table.EditTrigger.NoEditTriggers)
        table_layout.addWidget(self.borrowing_table)
        self.main_layout.addWidget(table_frame)

        # Pagination controls (20 rows per page)
        self._all_records = []
        self._page_size = 20
        self._current_page = 1

        pagination_row = QHBoxLayout()
        pagination_row.setSpacing(8)
        pagination_row.addStretch()
        self.prev_page_btn = QPushButton("◄")
        self.prev_page_btn.setFixedSize(40, 32)
        self.prev_page_btn.setEnabled(False)
        self.prev_page_btn.setStyleSheet(self._pagination_button_style())
        self.page_label = QLabel("Page 0 of 0")
        self.page_label.setFont(QFont("Poppins", 10))
        self.page_label.setStyleSheet("color: #374151; padding: 0 12px;")
        self.next_page_btn = QPushButton("►")
        self.next_page_btn.setFixedSize(40, 32)
        self.next_page_btn.setEnabled(False)
        self.next_page_btn.setStyleSheet(self._pagination_button_style())
        for btn in (self.prev_page_btn, self.next_page_btn):
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pagination_row.addWidget(self.prev_page_btn)
        pagination_row.addWidget(self.page_label)
        pagination_row.addWidget(self.next_page_btn)
        pagination_row.addStretch()
        self.main_layout.addLayout(pagination_row)

        self.prev_page_btn.clicked.connect(self._prev_page)
        self.next_page_btn.clicked.connect(self._next_page)

    def set_borrow_records(self, records):
        """Populate the borrowing table with a list of borrow record dicts and apply pagination."""
        try:
            self._all_records = list(records or [])
            self._current_page = 1
            self._refresh_table()
        except Exception as e:
            print(f"Error setting borrow records: {e}")

    def _pagination_button_style(self):
        return """
            QPushButton { 
                background-color: #e5e7eb; 
                color: #6b7280; 
                border-radius: 6px; 
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:enabled { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd);
                color: white; 
            }
            QPushButton:enabled:hover { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7);
            }
        """

    def _refresh_table(self):
        try:
            # Apply filters first
            records = list(getattr(self, '_all_records', []) or [])

            # helper to parse dates from record values
            def _to_date_obj(val):
                """Robustly convert various date/datetime string formats to a date object."""
                if not val:
                    return None
                if isinstance(val, date) and not isinstance(val, datetime):
                    return val
                if isinstance(val, datetime):
                    return val.date()
                s = str(val).strip()
                # Remove timezone info if present
                if '+' in s:
                    s = s.split('+', 1)[0]
                if 'Z' in s and s.endswith('Z'):
                    s = s[:-1]
                # Try fromisoformat (handles 'YYYY-MM-DD' and 'YYYY-MM-DD HH:MM:SS')
                try:
                    return datetime.fromisoformat(s).date()
                except Exception:
                    pass
                # Try common formats and fallback to extracting YYYY-MM-DD
                try:
                    return datetime.strptime(s[:10], '%Y-%m-%d').date()
                except Exception:
                    pass
                return None

            # compute status for a record
            def _compute_status(rec):
                raw_status = (rec.get('status') or '')
                status = str(raw_status).strip()
                if status:
                    return status
                borrow_d = _to_date_obj(rec.get('borrow_date'))
                due_d = _to_date_obj(rec.get('due_date'))
                return_d = _to_date_obj(rec.get('return_date'))
                if return_d:
                    return 'Returned'
                today = datetime.now().date()
                if due_d and today > due_d:
                    return 'Overdue'
                return 'Borrowed'

            # helper to format date-like values for display (YYYY-MM-DD)
            def _format_date(val):
                if not val:
                    return ''
                if isinstance(val, datetime):
                    return val.date().isoformat()
                try:
                    s = str(val).strip()
                    if ' ' in s:
                        s = s.split(' ')[0]
                    if 'T' in s:
                        s = s.split('T')[0]
                    return s[:10]
                except Exception:
                    return str(val)

            # get active filter values (use visible text for robustness)
            try:
                status_text = (self.status_filter.currentText() or '').strip().lower()
            except Exception:
                status_text = ''

            # Normalize visible status text to a canonical token for reliable matching
            status_token = None
            if status_text:
                if status_text.startswith('all'):
                    status_token = None
                elif 'borrow' in status_text:
                    status_token = 'borrowed'
                elif 'return' in status_text:
                    status_token = 'returned'
                elif 'over' in status_text:
                    status_token = 'overdue'
                else:
                    status_token = status_text

            try:
                df_q = self.date_from.date()
                dt_q = self.date_to.date()
                date_from_val = date(df_q.year(), df_q.month(), df_q.day()) if df_q is not None else None
                date_to_val = date(dt_q.year(), dt_q.month(), dt_q.day()) if dt_q is not None else None
            except Exception:
                date_from_val = None
                date_to_val = None

            # filter records
            filtered = []
            for rec in records:
                # date filter applies to borrow_date
                borrow_d = _to_date_obj(rec.get('borrow_date'))
                if date_from_val and (not borrow_d or borrow_d < date_from_val):
                    continue
                if date_to_val and (not borrow_d or borrow_d > date_to_val):
                    continue
                # status filter (use canonical token if provided)
                st = (_compute_status(rec) or '').lower()
                if status_token:
                    if status_token not in st:
                        continue
                filtered.append(rec)

            total = len(filtered)
            total_pages = max(1, (total + self._page_size - 1) // self._page_size) if total > 0 else 1

            if self._current_page < 1:
                self._current_page = 1
            if self._current_page > total_pages:
                self._current_page = total_pages

            start = (self._current_page - 1) * self._page_size
            end = min(start + self._page_size, total)
            page_items = filtered[start:end]

            # Clear table
            self.borrowing_table.setRowCount(0)
            self.borrowing_table.clearContents()


            # Populate visible page items
            for row_idx, record in enumerate(page_items):
                self.borrowing_table.insertRow(row_idx)

                # Title (moved to first column after removing Record ID)
                title_item = QTableWidgetItem(record.get('book_title', '') or '')
                title_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.borrowing_table.setItem(row_idx, 0, title_item)

                borrow_date = record.get('borrow_date', '')
                bd_item = QTableWidgetItem(_format_date(borrow_date))
                bd_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                self.borrowing_table.setItem(row_idx, 1, bd_item)

                due_date = record.get('due_date', '')
                dd_item = QTableWidgetItem(_format_date(due_date))
                dd_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                self.borrowing_table.setItem(row_idx, 2, dd_item)

                # Status computation (same logic as before)
                raw_status = (record.get('status') or '')

                # reuse outer _to_date_obj for row-level date parsing

                status = (str(raw_status).strip() or '')
                if not status:
                    borrow_d = _to_date_obj(record.get('borrow_date'))
                    due_d = _to_date_obj(record.get('due_date'))
                    return_d = _to_date_obj(record.get('return_date'))
                    if return_d:
                        status = 'Returned'
                    else:
                        today = datetime.now().date()
                        if due_d and today > due_d:
                            status = 'Overdue'
                        else:
                            status = 'Borrowed'

                status_item = QTableWidgetItem(status)
                status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                st_lower = status.lower()
                if 'borrow' in st_lower:
                    status_item.setForeground(QColor("#0d6efd"))
                elif 'return' in st_lower:
                    status_item.setForeground(QColor("#059669"))
                elif 'overdue' in st_lower:
                    status_item.setForeground(QColor("#dc2626"))

                self.borrowing_table.setItem(row_idx, 3, status_item)

            # Update pagination UI
            self.page_label.setText(f"Page {self._current_page} of {total_pages}")
            self.prev_page_btn.setEnabled(self._current_page > 1)
            self.next_page_btn.setEnabled(self._current_page < total_pages)

            if total == 0:
                # Keep the table visible but show a single placeholder row
                self.borrowing_table.setRowCount(0)
                self.borrowing_table.setRowCount(1)
                no_item = QTableWidgetItem("No records found")
                no_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                self.borrowing_table.setItem(0, 0, no_item)
                try:
                    self.borrowing_table.setSpan(0, 0, 1, self.borrowing_table.columnCount())
                except Exception:
                    pass
            else:
                self.borrowing_table.setVisible(True)

        except Exception as e:
            print(f"Error refreshing borrow table: {e}")

    def _next_page(self):
        self._current_page += 1
        self._refresh_table()

    def _prev_page(self):
        self._current_page -= 1
        self._refresh_table()

    def _on_filter_changed(self):
        try:
            # reset to first page and refresh when filters change
            self._current_page = 1
            self._refresh_table()
        except Exception:
            pass