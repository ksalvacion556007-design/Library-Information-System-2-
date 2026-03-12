#student_faculty_repository_view.py

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame,
    QLineEdit, QComboBox, QButtonGroup, QStackedWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QFontMetrics
from views.librarian_dashboard_view import RoundedIcon
from views import style_combobox
from PyQt6.QtWidgets import QHeaderView, QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor


class StudentFacultyRepositoryView(QWidget):
    def __init__(self, parent=None, user_data: dict | None = None):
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

        # default active
        try:
            self.repo_btn.setChecked(True)
        except Exception:
            pass

        sidebar_layout.addStretch()

        # Content area: use a QStackedWidget so we can swap pages smoothly
        self.content_stack = QStackedWidget()

        # Repository page (where existing UI will be added)
        self.repo_page = QWidget()
        self.main_layout = QVBoxLayout(self.repo_page)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        self.content_stack.addWidget(self.repo_page)

        self.root_layout.addWidget(self.sidebar)
        self.root_layout.addWidget(self.content_stack, stretch=1)

        # Header (icon + blue title)
        header = QLabel("📚 Book Repository")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)
        header.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        header.setStyleSheet("color: #0d6efd;")
        self.main_layout.addWidget(header)

        # Search and Filter Row
        search_filter_row = QHBoxLayout()
        search_filter_row.setSpacing(10)

        # Search Box
        search_label = QLabel("Search:")
        search_label.setFont(QFont("Poppins", 10))
        search_label.setStyleSheet("color: #374151;")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by book title or author...")
        self.search_input.setFixedHeight(36)
        self.search_input.setFont(QFont("Poppins", 10))
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0 12px;
                color: #111827;
            }
            QLineEdit:focus {
                border: 2px solid #0d6efd;
            }
        """)

        # Genre Filter Dropdown
        filter_label = QLabel("Genre")
        filter_label.setFont(QFont("Poppins", 10))
        filter_label.setStyleSheet("color: #374151;")

        self.genre_filter = QComboBox()
        self.genre_filter.setFixedHeight(36)
        self.genre_filter.setFont(QFont("Poppins", 10))
        self.genre_filter.setStyleSheet("""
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
            style_combobox(self.genre_filter)
        except Exception:
            pass

        search_filter_row.addWidget(search_label)
        search_filter_row.addWidget(self.search_input, 3)
        search_filter_row.addWidget(filter_label)
        search_filter_row.addWidget(self.genre_filter, 1)
        search_filter_row.addStretch()

        self.main_layout.addLayout(search_filter_row)

        # Books table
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

        self.books_table = QTableWidget(0, 5)
        self.books_table.setHorizontalHeaderLabels(["Book Title", "Author", "Genre", "Shelf Mark", "Quantity"])
        self.books_table.setSelectionBehavior(self.books_table.SelectionBehavior.SelectRows)
        self.books_table.setSelectionMode(self.books_table.SelectionMode.SingleSelection)
        # Blue-themed header + visible gridlines to align columns with headers
        self.books_table.setStyleSheet("""
            QTableWidget { background-color: white; alternate-background-color: #f7f9fc; border: none; gridline-color: #edf0f5; }
            QTableWidget::item { color: #0b1724; padding: 6px 4px; }
            QTableWidget::item:selected { background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #e8f4ff, stop:1 #d0e8ff); color: #0b1724; }
            QHeaderView::section { 
                background-color: #f3f4f6;
                color: #374151;
                border: none;
                border-bottom: 1px solid #e5e7eb;
                padding: 10px;
                font: bold 11pt "Poppins";
            }
        """)
        self.books_table.setAlternatingRowColors(True)
        # show gridlines so column separators line up with header borders
        self.books_table.setShowGrid(True)
        try:
            # use module-level Qt import (avoid local import which breaks earlier uses)
            self.books_table.setGridStyle(Qt.PenStyle.SolidLine)
        except Exception:
            pass
        self.books_table.verticalHeader().setVisible(False)

        header = self.books_table.horizontalHeader()
        header.setStretchLastSection(False)
        # Title and Author share remaining space; give Shelf Mark extra space
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Book Title
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Author
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Genre
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # Shelf Mark (allocate remaining space)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Quantity
        # Ensure Shelf column has a reasonable minimum width
        try:
            self.books_table.setColumnWidth(3, 220)
        except Exception:
            pass

        self.books_table.setEditTriggers(self.books_table.EditTrigger.NoEditTriggers)
        table_layout.addWidget(self.books_table)
        self.main_layout.addWidget(table_frame)

        # Pagination controls (20 rows per page)
        self._all_books = []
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
    def set_books(self, books):
        """Populate the books table with a list of book dicts."""
        try:
            # store and paginate
            self._all_books = list(books or [])
            # initialize page index
            try:
                self._current_page = 1
            except Exception:
                self._current_page = 1
            self._refresh_table()
        except Exception:
            pass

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
            records = getattr(self, '_all_books', []) or []
            total = len(records)
            page_size = getattr(self, '_page_size', 20)
            total_pages = max(1, (total + page_size - 1) // page_size) if total > 0 else 1

            if not hasattr(self, '_current_page') or self._current_page < 1:
                self._current_page = 1
            if self._current_page > total_pages:
                self._current_page = total_pages

            start = (self._current_page - 1) * page_size
            end = min(start + page_size, total)
            page_items = records[start:end]

            # clear and populate
            self.books_table.setRowCount(0)
            for row_idx, book in enumerate(page_items):
                self.books_table.insertRow(row_idx)
                title_item = QTableWidgetItem(book.get('title', '') or '')
                title_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.books_table.setItem(row_idx, 0, title_item)

                author_item = QTableWidgetItem(book.get('author', '') or '')
                author_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.books_table.setItem(row_idx, 1, author_item)

                genre_item = QTableWidgetItem(book.get('genre', '') or '')
                genre_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.books_table.setItem(row_idx, 2, genre_item)

                shelf_item = QTableWidgetItem(book.get('shelf_mark', '') or '')
                shelf_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.books_table.setItem(row_idx, 3, shelf_item)

                qty_item = QTableWidgetItem(str(book.get('quantity', 0)))
                qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.books_table.setItem(row_idx, 4, qty_item)

            # update pagination UI
            try:
                self.page_label.setText(f"Page {self._current_page} of {total_pages}")
                self.prev_page_btn.setEnabled(self._current_page > 1)
                self.next_page_btn.setEnabled(self._current_page < total_pages)
            except Exception:
                pass
        except Exception:
            pass

    def _next_page(self):
        try:
            self._current_page += 1
            self._refresh_table()
        except Exception:
            pass

    def _prev_page(self):
        try:
            self._current_page -= 1
            self._refresh_table()
        except Exception:
            pass

    def populate_genre_filter(self, genres):
        """Populate the genre filter dropdown with genres."""
        try:
            self.genre_filter.clear()
            self.genre_filter.addItem("All Genres", None)  # Default option
            for genre in genres or []:
                self.genre_filter.addItem(genre.get('genre_name', ''), genre.get('id'))
        except Exception:
            pass