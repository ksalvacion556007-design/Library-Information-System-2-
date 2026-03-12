#librarian_Borrowing_view.py

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame,
    QLineEdit, QComboBox, QHeaderView, QGraphicsDropShadowEffect, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor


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


class LibrarianBorrowingView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Global styling for this view including table header/grid and combobox dropdown
        self.setStyleSheet("""
            QWidget { background-color: #f7f9fc; font-family: Poppins, Arial; }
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
        # Header: icon + title (matches other pages)
        header = QLabel("📋 Borrowing Records")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)
        header.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        header.setStyleSheet("color: #000000;")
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

        # Search input (real-time)
        search_label = QLabel("Search:")
        search_label.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        search_label.setStyleSheet("color: #374151; border: none;")
        search_layout.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, book title, or status...")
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

        # Note: search is real-time via `self.search_input.textChanged`

        # Status filter
        status_label = QLabel("Status:")
        status_label.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #374151; border: none;")
        search_layout.addWidget(status_label)

        self.status_filter = QComboBox()
        self.status_filter.setFixedHeight(38)
        self.status_filter.setFont(QFont("Poppins", 10))
        self.status_filter.setStyleSheet("""
            QComboBox {
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 8px 12px;
                background-color: #f9fafb;
                min-width: 120px;
            }
            QComboBox:focus {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 8px;
            }
            QComboBox QAbstractItemView {
                min-width: 150px;
                padding: 4px;
                background-color: white;
                color: #111827;
                border: 1px solid #d1d5db;
                selection-background-color: #cfe8ff;
                selection-color: #003366;
            }
            QComboBox QAbstractItemView::item {
                padding: 6px 12px;
                min-height: 28px;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #e8f4ff;
            }
            QComboBox QAbstractItemView::item:selected {
                background: #cfe8ff;
                color: #003366;
            }
        """)
        search_layout.addWidget(self.status_filter, 1)

        self.main_layout.addWidget(search_frame)

        # ==================== ACTION BUTTONS ====================
        action_row = QHBoxLayout()
        action_row.setSpacing(10)
        action_widget = QWidget()
        action_widget.setLayout(action_row)
        self.action_widget = action_widget

        # Always-enabled buttons
        self.record_borrow_btn = QPushButton("➕ Record New Borrowing")
        self.record_borrow_btn.setFixedHeight(40)
        self.record_borrow_btn.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        self.record_borrow_btn.setStyleSheet("""
            QPushButton {
                background-color: #16a34a;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #15803d;
            }
        """)
        action_row.addWidget(self.record_borrow_btn)

        # Export users CSV button
        self.export_users_btn = QPushButton("⬇️ Export Users CSV")
        self.export_users_btn.setFixedHeight(40)
        self.export_users_btn.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        self.export_users_btn.setStyleSheet("""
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
        action_row.addWidget(self.export_users_btn)

        # Import borrowing CSV button
        self.import_btn = QPushButton("⬆️ Import Borrowing CSV")
        self.import_btn.setFixedHeight(40)
        self.import_btn.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        self.import_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #d97706;
            }
        """)
        action_row.addWidget(self.import_btn)

        # Top-level action buttons removed; actions are per-row now
        action_row.addStretch()

        self.main_layout.addWidget(self.action_widget)

        # ==================== BORROWING TABLE ====================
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

        # No results message label (hidden by default) - IMPROVED LAYOUT
        self.no_results_label = QLabel("No records found")
        self.no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.no_results_label.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        self.no_results_label.setStyleSheet("color: #9ca3af; padding: 60px 20px;")
        self.no_results_label.setMinimumHeight(300)
        self.no_results_label.setVisible(False)
        table_layout.addWidget(self.no_results_label)

        # Borrowing records table: Name, Title, Status, Actions (ID removed)
        self.borrowing_table = SelectableTable(0, 4)
        self.borrowing_table.setHorizontalHeaderLabels([
            "Name", "Title", "Status", "Actions"
        ])
        # Disable row selection highlight (actions are via buttons)
        try:
            self.borrowing_table.setSelectionMode(self.borrowing_table.SelectionMode.NoSelection)
            self.borrowing_table.setSelectionBehavior(self.borrowing_table.SelectionBehavior.SelectRows)
        except Exception:
            pass
        self.borrowing_table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                gridline-color: #f3f4f6;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #e8f4ff, stop:1 #d0e8ff);
                color: #0b1724;
                font-weight: 600;
            }
            QHeaderView::section {
                background-color: #f3f4f6;
                color: #374151;
                border: none;
                border-bottom: 2px solid #e5e7eb;
                padding: 12px;
                font: bold 11pt "Poppins";
            }
            /* Hide the up/down sort arrows in header */
            QHeaderView::up-arrow, QHeaderView::down-arrow { width: 0px; height: 0px; }
        """)
        self.borrowing_table.setAlternatingRowColors(True)
        self.borrowing_table.setShowGrid(True)
        self.borrowing_table.verticalHeader().setVisible(False)

        # Configure column widths and minimum sizes so headers are readable
        header = self.borrowing_table.horizontalHeader()
        header.setMinimumSectionSize(60)
        # Align header text left and vertically centered, and hide sort arrow
        try:
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            header.setSortIndicatorShown(False)
        except Exception:
            pass
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Name
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Title
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)    # Status
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)    # Actions

        # Set column widths
        try:
            self.borrowing_table.setColumnWidth(2, 120)
        except Exception:
            pass
        try:
            self.borrowing_table.setColumnWidth(3, 320)
        except Exception:
            pass

        # Match admin Manage Users row height for consistent vertical spacing
        try:
            self.borrowing_table.verticalHeader().setDefaultSectionSize(60)
        except Exception:
            pass

        # DISABLE sorting to prevent cell widget issues
        self.borrowing_table.setSortingEnabled(False)

        self.borrowing_table.setEditTriggers(self.borrowing_table.EditTrigger.NoEditTriggers)
        table_layout.addWidget(self.borrowing_table)
        self.main_layout.addWidget(table_frame)

        # Pagination controls (20 rows per page) - create once for consistent behaviour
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

    # ==================== HELPER METHODS ====================

    def set_borrowing_records(self, records):
        """Populate the borrowing table with a list of record dictionaries."""
        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\n[LibrarianBorrowingView.set_borrowing_records] received {len(records or [])} records\n")
            except Exception:
                pass
            # store full dataset and setup pagination
            self._all_records = list(records or [])
            # Initialize pagination defaults if not present
            if not hasattr(self, '_page_size'):
                self._page_size = 20
            self._current_page = 1

            # Refresh table to show first page
            try:
                self._refresh_table()
            except Exception as e:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\n[LibrarianBorrowingView.set_borrowing_records] _refresh_table raised: {e}\n")
                except Exception:
                    pass
                raise

        except Exception as e:
            print(f"Error setting borrowing records: {e}")
            import traceback
            traceback.print_exc()

    def set_status_filter_items(self, statuses):
        """Populate status filter dropdown"""
        self.status_filter.clear()
        for status in statuses:
            self.status_filter.addItem(status)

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
        """Refresh table display based on current page and page size."""
        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\n[LibrarianBorrowingView._refresh_table] start total={len(self._all_records)} page={self._current_page}\n")
            except Exception:
                pass
            total = len(self._all_records)
            total_pages = max(1, (total + self._page_size - 1) // self._page_size) if total > 0 else 1

            if self._current_page < 1:
                self._current_page = 1
            if self._current_page > total_pages:
                self._current_page = total_pages

            start = (self._current_page - 1) * self._page_size
            end = min(start + self._page_size, total)
            page_items = self._all_records[start:end]

            # Clear table completely
            self.borrowing_table.setRowCount(0)
            self.borrowing_table.clearContents()

            # Set new row count
            self.borrowing_table.setRowCount(len(page_items))

            for row_idx, record in enumerate(page_items):
                # Ensure record has all required fields
                record_id = record.get('record_id') or record.get('id') or ''
                user_id = record.get('user_id') or ''
                book_id = record.get('book_id') or ''
                # Student/Faculty id from DB (preferred key)
                sf_id = record.get('student_faculty_id') or record.get('id_display') or record.get('user_id') or ''

                # Determine display name first
                raw_name = (record.get('name') or '').strip()
                id_display = str(record.get('id_display') or '').strip()

                if raw_name:
                    name_text = raw_name
                elif id_display:
                    name_text = id_display
                else:
                    name_text = f"User {user_id}" if user_id else 'Unknown User'

                # Column 0: Name (store record id in UserRole)
                name_item = QTableWidgetItem(name_text)
                name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                try:
                    name_item.setData(Qt.ItemDataRole.UserRole, record_id)
                except Exception:
                    pass

                # Column 1: Title
                title_text = (record.get('title') or '').strip()
                if not title_text or title_text == '-':
                    title_text = f"Book {book_id}" if book_id else 'Unknown Book'

                title_item = QTableWidgetItem(title_text)
                title_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

                # Column 3: Status
                status_text = str(record.get('status') or 'borrowed').strip()
                status_item = QTableWidgetItem(status_text)
                status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                # Color-code status values for visibility
                try:
                    st = status_text.lower()
                    if st == 'overdue':
                        status_item.setForeground(QColor('#dc2626'))
                    elif st in ('borrowed', 'active'):
                        status_item.setForeground(QColor('#0d6efd'))
                    elif st == 'returned':
                        status_item.setForeground(QColor('#198754'))
                    else:
                        status_item.setForeground(QColor('#6b7280'))
                except Exception:
                    pass

                # Set items in table (Name, Title, Status)
                self.borrowing_table.setItem(row_idx, 0, name_item)
                self.borrowing_table.setItem(row_idx, 1, title_item)
                self.borrowing_table.setItem(row_idx, 2, status_item)

                # Column 3: Actions widget - create and set AFTER setting items
                actions_widget = self._create_actions_widget(record_id)

                # Set cell widget
                self.borrowing_table.setCellWidget(row_idx, 3, actions_widget)
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"[LibrarianBorrowingView._refresh_table] populated row {row_idx} record_id={record.get('record_id')}\n")
                except Exception:
                    pass

            # Update pagination controls
            self.page_label.setText(f"Page {self._current_page} of {total_pages}")
            self.prev_page_btn.setEnabled(self._current_page > 1)
            self.next_page_btn.setEnabled(self._current_page < total_pages)

            # Show/hide no results message
            if total == 0:
                self.show_no_results_message()
            else:
                self.borrowing_table.setVisible(True)
                self.no_results_label.setVisible(False)
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"[LibrarianBorrowingView._refresh_table] end displayed={len(page_items)}\n")
            except Exception:
                pass

        except Exception as e:
            print(f"Error refreshing borrowing table: {e}")
            import traceback
            traceback.print_exc()

    def _create_actions_widget(self, record_id):
        """Create actions widget with View, Edit, Delete buttons."""
        actions_widget = QWidget()
        actions_widget.setStyleSheet("background-color: transparent; border: none;")
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(10, 10, 10, 10)
        actions_layout.setSpacing(8)
        actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)

        # View button
        view_btn = QPushButton("👁️ View")
        view_btn.setFixedSize(80, 24)
        view_btn.setFont(QFont("Poppins", 9))
        view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        view_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        view_btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 0px 10px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
        """)
        view_btn.clicked.connect(lambda checked=False, rid=record_id: self._on_view_clicked(rid))

        # Edit button
        edit_btn = QPushButton("✏️ Edit")
        edit_btn.setFixedSize(95, 24)
        edit_btn.setFont(QFont("Poppins", 9))
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        edit_btn.setStyleSheet("""
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd);
                color: white; 
                border: none; 
                border-radius: 6px; 
                padding: 0px 12px;
                font-weight: 600;
            }
            QPushButton:hover { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7);
            }
        """)
        edit_btn.clicked.connect(lambda checked=False, rid=record_id: self._on_edit_clicked(rid))

        # Delete button (enabled only when status == 'returned')
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.setFixedSize(105, 24)
        delete_btn.setFont(QFont("Poppins", 9))
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Determine record status from stored dataset so we can enable/disable delete
        record = None
        try:
            for r in (getattr(self, '_all_records', []) or []):
                if str(r.get('record_id') or r.get('id') or r.get('id_display') or '') == str(record_id):
                    record = r
                    break
        except Exception:
            record = None

        status_val = (record.get('status') if record else '') or ''
        is_enabled = str(status_val).strip().lower() == 'returned'

        if is_enabled:
            delete_btn.setStyleSheet("""
                QPushButton { 
                    background-color: #dc2626; 
                    color: white; 
                    border: none; 
                    border-radius: 6px; 
                    padding: 0px 12px;
                    font-weight: 500;
                }
                QPushButton:hover { 
                    background-color: #b91c1c; 
                }
            """)
        else:
            # muted disabled style
            delete_btn.setStyleSheet("""
                QPushButton { 
                    background-color: #f3f4f6; 
                    color: #9ca3af; 
                    border: 1px solid #e5e7eb; 
                    border-radius: 6px; 
                    padding: 0px 12px;
                    font-weight: 500;
                }
            """)
        delete_btn.setEnabled(is_enabled)
        delete_btn.clicked.connect(lambda checked=False, rid=record_id: self._on_delete_clicked(rid))

        # Add buttons to layout
        actions_layout.addWidget(view_btn)
        actions_layout.addWidget(edit_btn)
        actions_layout.addWidget(delete_btn)

        return actions_widget

    def _next_page(self):
        self._current_page += 1
        self._refresh_table()

    def _prev_page(self):
        self._current_page -= 1
        self._refresh_table()

    def _on_view_clicked(self, record_id):
        """Placeholder - controller should override this with actual handler."""
        print(f"View clicked for record_id: {record_id}")

    def _on_edit_clicked(self, record_id):
        """Placeholder - controller should override this with actual handler."""
        print(f"Edit clicked for record_id: {record_id}")

    def _on_delete_clicked(self, record_id):
        """Placeholder - controller should override this with actual handler."""
        print(f"Delete clicked for record_id: {record_id}")

    def show_no_results_message(self):
        """Show 'No records found' message"""
        self.borrowing_table.setVisible(False)
        self.no_results_label.setVisible(True)

    def get_selected_rows(self):
        """Get list of selected row indices"""
        return list(set(index.row() for index in self.borrowing_table.selectedIndexes()))

    def get_record_status(self, row):
        """Get the status of a record at the given row"""
        status_item = self.borrowing_table.item(row, 2)
        return status_item.text() if status_item else ""

    # ----------------- UI helpers -----------------
    def show_error(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def show_info(self, title, message):
        QMessageBox.information(self, title, message)

    def get_save_filename(self, suggested_name="borrowing_records.csv"):
        filename, _ = QFileDialog.getSaveFileName(self, "Save Borrowing Records CSV", suggested_name, "CSV Files (*.csv)")
        return filename

    def get_open_filename(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Open Borrowing CSV", "", "CSV Files (*.csv)")
        return filename

    def confirm_prompt(self, title, message):
        """Show a yes/no confirmation dialog. Returns True if user confirms."""
        res = QMessageBox.question(self, title, message, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return res == QMessageBox.StandardButton.Yes
    
    def schedule_sync(self, callback, delay_ms=0):
        """Schedule a callback on the Qt main thread after `delay_ms` milliseconds.
        Controllers should call this instead of importing QTimer.
        """
        try:
            from PyQt6.QtCore import QTimer
            try:
                QTimer.singleShot(int(delay_ms) if delay_ms else 0, callback)
            except Exception:
                try:
                    callback()
                except Exception:
                    pass
        except Exception:
            try:
                callback()
            except Exception:
                pass
    # Note: Data normalization and CSV import processing live in
    # `models.borrowing_service.BorrowingService` and should be invoked
    # by controllers. The view remains presentation-only.