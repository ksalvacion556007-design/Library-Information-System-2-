#librarian_BookManagement_view.py 

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame,
    QLineEdit, QComboBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtWidgets import QHeaderView, QGraphicsDropShadowEffect
from views import style_combobox
from PyQt6.QtWidgets import QMessageBox
from views.librarian_BookManagementPopUps_view import ConfirmDeleteBookPopup


class SelectableTable(QTableWidget):
    def mousePressEvent(self, event):
        index = self.indexAt(event.pos())
        if index.isValid():
            row = index.row()
            try:
                if self.selectionModel().isRowSelected(row):
                    self.clearSelection()
                    return
            except Exception:
                pass
        super().mousePressEvent(event)


class LibrarianBookManagementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Global styling for this view including table header/grid and combobox dropdown
        self.setStyleSheet("""
            QDialog, QWidget { background-color: #f7f9fc; font-family: Poppins, Arial; }
            QHeaderView::section {
                background: #eef3fb;
                padding: 8px 6px;
                border-right: 1px solid #edf0f5;
                border-bottom: 1px solid #edf0f5;
            }
            QTableWidget { gridline-color: #edf0f5; alternate-background-color: #f7f9fc; }
            QTableWidget::item { padding: 4px; }
            QComboBox QAbstractItemView { background-color: white; selection-background-color: #cfe8ff; selection-color: #003366; }
            QComboBox QAbstractItemView::item:hover { background: #e8f4ff; }
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # ==================== HEADER ====================
        header = QLabel("📚 Book Management")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)
        header.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        header.setStyleSheet("color: #1f2937;")
        self.main_layout.addWidget(header)

        # ==================== SEARCH & FILTER SECTION ====================
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame { 
                background-color: white; 
                border: 1px solid #e5e7eb; 
                border-radius: 12px; 
                padding: 15px;
            }
        """)
        search_layout = QHBoxLayout(search_frame)
        search_layout.setSpacing(12)

        # Search label + combined search input (search by title or author)
        search_label = QLabel("SEARCH")
        search_label.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        search_label.setStyleSheet("color: #374151; border: none; padding-right:6px;")
        # Allow enough width so the full word 'SEARCH' fits across platforms
        try:
            search_label.setFixedWidth(100)
            search_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        except Exception:
            pass
        search_layout.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("search by title and author")
        self.search_input.setFixedHeight(38)
        self.search_input.setFont(QFont("Poppins", 10))
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 8px 12px;
                background-color: #f9fafb;
                color: #111827;
            }
            QLineEdit:empty {
                color: #9ca3af;
            }
            QLineEdit:focus {
                border: 2px solid #0d6efd;
                background-color: white;
            }
        """)
        search_layout.addWidget(self.search_input, 3)

        # Maintain backward-compatibility for controllers that expect these attributes
        self.title_search_input = self.search_input
        self.author_search_input = self.search_input

        # Genre filter (no icon)
        genre_label = QLabel("Genre")
        genre_label.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        genre_label.setStyleSheet("color: #374151; border: none;")
        search_layout.addWidget(genre_label)
        # Ensure dropdown selection items are visible by applying a safe dropdown style to all comboboxes
        # This will make hovered/selected items use a visible background and text color.
        # We apply it after widgets are created so it affects child QComboBox views.
        for _cb in self.findChildren(QComboBox):
            try:
                _cb.setStyleSheet("QComboBox QAbstractItemView { background-color: white; selection-background-color: #cfe8ff; selection-color: #003366; } QComboBox QAbstractItemView::item:hover { background: #e8f4ff; }")
            except Exception:
                pass

        self.genre_filter = QComboBox()
        self.genre_filter.setFixedHeight(38)
        # Keep genre filter compact so it doesn't dominate the row
        self.genre_filter.setFixedWidth(180)
        self.genre_filter.setFont(QFont("Poppins", 10))
        self.genre_filter.setStyleSheet("""
            QComboBox {
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 8px 12px;
                background-color: #f9fafb;
            }
            QComboBox:focus {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 8px;
            }
        """)
        try:
            # Ensure the combo is non-editable and styled consistently
            self.genre_filter.setEditable(False)
            style_combobox(self.genre_filter)
        except Exception:
            pass
        search_layout.addWidget(self.genre_filter, 1)

        # (Search button already placed next to author input above; clear button removed)

        # Action buttons (Add + Edit/Delete selection-activated)
        action_row = QHBoxLayout()
        action_row.setSpacing(10)

        self.add_book_btn = QPushButton("➕ Add New Book")
        self.add_book_btn.setFixedHeight(40)
        self.add_book_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self.add_book_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #0a58ca;
            }
        """)
        action_row.addWidget(self.add_book_btn)

        # (Refresh button removed — reloads are handled programmatically)

        action_row.addStretch()

        self.main_layout.addLayout(action_row)
        self.main_layout.addWidget(search_frame)

        # (Top action buttons already created above in the search area)

        # ==================== BOOKS TABLE ====================
        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)

        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 36))
        table_frame.setGraphicsEffect(shadow)

        self.books_table = SelectableTable(0, 6)
        self.books_table.setHorizontalHeaderLabels([
            "Title", "Author", "Genre", "Shelf Location", "Quantity", "Actions"
        ])
        # Disable selection highlighting and interaction in the table
        self.books_table.setSelectionBehavior(self.books_table.SelectionBehavior.SelectRows)
        self.books_table.setSelectionMode(self.books_table.SelectionMode.NoSelection)
        # Enable word-wrap so long text can flow to multiple lines and be visible
        self.books_table.setWordWrap(True)
        self.books_table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                gridline-color: #f3f4f6;
            }
            QTableWidget::item {
                padding: 8px;
            }
            /* Selection is disabled so no selected-item styles are needed. */
            QHeaderView::section {
                background-color: #f3f4f6;
                color: #374151;
                border: none;
                border-bottom: 2px solid #e5e7eb;
                padding: 12px;
                font: bold 11pt "Poppins";
            }
        """)
        self.books_table.setAlternatingRowColors(True)
        self.books_table.setShowGrid(True)
        self.books_table.verticalHeader().setVisible(False)

        # Configure column widths
        header = self.books_table.horizontalHeader()
        # Use ResizeToContents for Title/Author so columns expand to show long text
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # Title
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)  # Author
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Genre
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Shelf
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Quantity
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Actions
        self.books_table.setColumnWidth(5, 180)

        self.books_table.setEditTriggers(self.books_table.EditTrigger.NoEditTriggers)
        table_layout.addWidget(self.books_table)
        self.main_layout.addWidget(table_frame)

    # ==================== HELPER METHODS ====================

    def set_books(self, books):
        """Populate the books table with a list of book dictionaries."""
        try:
            self.books_table.setRowCount(0)

            for row_idx, book in enumerate(books or []):
                self.books_table.insertRow(row_idx)

                # Ensure row is tall enough to display action buttons
                self.books_table.setRowHeight(row_idx, 52)

                # Title (store book_id in UserRole so controllers can retrieve it)
                title_item = QTableWidgetItem(book.get('title', ''))
                title_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                try:
                    title_item.setData(Qt.ItemDataRole.UserRole, book.get('book_id'))
                except Exception:
                    pass
                self.books_table.setItem(row_idx, 0, title_item)

                # Author
                author_item = QTableWidgetItem(book.get('author', ''))
                author_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                self.books_table.setItem(row_idx, 1, author_item)

                # Genre (stored as text in your database)
                genre_item = QTableWidgetItem(book.get('genre', 'N/A'))
                genre_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.books_table.setItem(row_idx, 2, genre_item)

                # Shelf Location
                shelf_item = QTableWidgetItem(book.get('shelf_location', 'N/A'))
                shelf_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.books_table.setItem(row_idx, 3, shelf_item)

                # Quantity
                quantity_item = QTableWidgetItem(str(book.get('quantity', 0)))
                quantity_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.books_table.setItem(row_idx, 4, quantity_item)

                    # Actions column will be populated by controller with buttons
                self.books_table.setItem(row_idx, 5, QTableWidgetItem(''))

                # If no rows were added (empty result), show a neat placeholder row
                if self.books_table.rowCount() == 0:
                    try:
                        self.books_table.setRowCount(1)
                        placeholder = QTableWidgetItem("No books found for the selected genre or search.")
                        placeholder.setFlags(Qt.ItemFlag.ItemIsEnabled)
                        placeholder.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.books_table.setItem(0, 0, placeholder)
                        try:
                            # Span the placeholder across the main data columns (0..4); keep Actions column empty
                            self.books_table.setSpan(0, 0, 1, 5)
                        except Exception:
                            pass
                        # Keep a sensible minimum row height so the table area doesn't collapse
                        try:
                            self.books_table.setRowHeight(0, 48)
                        except Exception:
                            pass
                    except Exception:
                        pass

                # After populating, resize rows and important columns so long text is visible
            try:
                header = self.books_table.horizontalHeader()
                header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
                header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
                self.books_table.resizeRowsToContents()
                # Keep the actions column fixed width
                header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
                self.books_table.setColumnWidth(5, 180)
            except Exception:
                pass

            # Ensure action buttons column cell widgets will be added by controller

            # Connect selection change to enable top action buttons (no-op since selection disabled)
            try:
                self.books_table.itemSelectionChanged.connect(self._update_action_states)
            except Exception:
                pass

        except Exception as e:
            print(f"Error setting books: {e}")

    def set_genre_filter_items(self, genres):
        """Populate genre filter dropdown"""
        self.genre_filter.clear()
        self.genre_filter.addItem("All Genres", None)
        for genre in genres:
            # support either 'genre_name' or 'name'
            name = genre.get('genre_name') or genre.get('name') or ''
            self.genre_filter.addItem(name, genre['id'])

    def _update_action_states(self):
        # No top-level edit/delete buttons; keep as placeholder if needed later
        return

    def add_action_buttons(self, row_idx, edit_callback, delete_callback):
        """Create Edit/Delete buttons for a table row and attach callbacks.
        The controller should supply callbacks that accept no arguments (or accept the
        QPushButton default `checked` param).
        """
        try:
            from PyQt6.QtWidgets import QWidget, QHBoxLayout
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setFixedHeight(32)
            edit_btn.setFont(QFont("Poppins", 9))
            edit_btn.setStyleSheet('''
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d6efd, stop:1 #0a58ca);
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0a58ca, stop:1 #084bb0);
                }
            ''')

            delete_btn = QPushButton("🗑️ Delete")
            delete_btn.setFixedHeight(32)
            delete_btn.setFont(QFont("Poppins", 9))
            delete_btn.setStyleSheet('''
                QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; padding: 6px 12px; font-weight: 600; }
                QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991217); }
            ''')

            # wire callbacks with safe wrappers to catch/log errors
            try:
                def _safe_call(cb):
                    def _inner(*a, **k):
                        try:
                            return cb(*a, **k)
                        except Exception as e:
                            try:
                                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                    import traceback
                                    _f.write('\nAction callback error:\n')
                                    _f.write(traceback.format_exc())
                            except Exception:
                                pass
                    return _inner
                edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                edit_btn.setToolTip('Edit this book')
                delete_btn.setToolTip('Delete / Archive this book')
                try:
                    edit_btn.clicked.connect(_safe_call(edit_callback))
                except Exception:
                    try:
                        edit_btn.clicked.connect(edit_callback)
                    except Exception:
                        pass
                try:
                    delete_btn.clicked.connect(_safe_call(delete_callback))
                except Exception:
                    try:
                        delete_btn.clicked.connect(delete_callback)
                    except Exception:
                        pass
            except Exception:
                try:
                    edit_btn.clicked.connect(edit_callback)
                except Exception:
                    pass
                try:
                    delete_btn.clicked.connect(delete_callback)
                except Exception:
                    pass

            # pack into a widget and set as cell widget
            container = QWidget()
            layout = QHBoxLayout(container)
            layout.setContentsMargins(4, 4, 4, 4)
            layout.setSpacing(6)
            layout.addWidget(edit_btn)
            layout.addWidget(delete_btn)
            # Actions column is index 5 (0-based columns: 0..5)
            self.books_table.setCellWidget(row_idx, 5, container)
        except Exception as e:
            print(f"Failed to add action buttons for row {row_idx}: {e}")


    # ----------------- Table / selection helpers (expose to controller) -----------------
    def row_count(self):
        return self.books_table.rowCount()

    def get_book_id(self, row_idx):
        try:
            # After removing visible ID column we store book_id in the Title item's UserRole
            item = self.books_table.item(row_idx, 0)
            if item is None:
                return None
            try:
                bid = item.data(Qt.ItemDataRole.UserRole)
                if bid is not None:
                    return int(bid)
            except Exception:
                pass
            try:
                return int(item.text())
            except Exception:
                return None
        except Exception:
            return None

    def get_book_title(self, row_idx):
        try:
            # Title is stored in column 0
            item = self.books_table.item(row_idx, 0)
            return item.text() if item is not None else ''
        except Exception:
            return ''

    def get_selected_row(self):
        selected = self.books_table.selectedIndexes()
        if not selected:
            return None, None
        row = selected[0].row()
        return row, self.get_book_id(row)

    # ----------------- Message helpers (wrap QMessageBox) -----------------
    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def confirm_delete(self, book_title):
        """Show delete confirmation and return True if user confirms."""
        try:
            popup = ConfirmDeleteBookPopup(book_title)
            return popup.exec()
        except Exception:
            # Fallback to a simple QMessageBox
            res = QMessageBox.question(self, "Confirm Delete", f"Delete '{book_title}'?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            return res == QMessageBox.StandardButton.Yes

# ================================================================
# END OF FILE
# ================================================================