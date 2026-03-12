from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QTableWidget, QPushButton, QTableWidgetItem
from PyQt6.QtWidgets import QHeaderView, QSizePolicy
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QTimer
from views import style_header


class LibArchiveView(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(900, 600)

        self._on_restore_clicked = None  # controller will assign
        self._on_view_shown = None  # controller may assign to auto-load

        layout = QVBoxLayout(self)
        header_row = QHBoxLayout()

        icon_label = QLabel("📦")
        icon_label.setFont(QFont("Arial", 20))
        icon_label.setFixedSize(44, 44)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("""
            QLabel { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e88e5, stop:1 #1976d2);
                color: white; border-radius: 8px; }
        """)
        header_row.addWidget(icon_label)
        header_row.addSpacing(12)

        title = QLabel("Archive")
        style_header(title, color="#000000", font_family="Arial", size=20)
        header_row.addWidget(title)
        header_row.addStretch()

        layout.addLayout(header_row)

        # Selector
        selector_row = QHBoxLayout()
        selector_row.addStretch()
        self.selector = QComboBox()
        self.selector.addItems(["Genres", "Shelf Marks", "Books", "Borrowing Records"])
        self.selector.setFixedWidth(250)

        # ✅ FIX: make hovered/selected item readable (no white-on-white)
        # NOTE: This targets the popup menu (QAbstractItemView) used by QComboBox.
        try:
            self.selector.setStyleSheet('''
                QComboBox { background-color: white; color: #000000; }
                QComboBox::drop-down { border: 0px; }

                QComboBox QAbstractItemView {
                    background-color: white;
                    color: #000000;
                    selection-background-color: #1e88e5; /* fallback */
                    selection-color: #ffffff;
                    outline: 0;
                }

                QComboBox QAbstractItemView::item {
                    padding: 6px 10px;
                }

                QComboBox QAbstractItemView::item:hover {
                    background-color: #1e88e5;
                    color: #ffffff;
                }

                QComboBox QAbstractItemView::item:selected {
                    background-color: #1e88e5;
                    color: #ffffff;
                }
            ''')
        except Exception:
            pass

        selector_row.addWidget(self.selector)

        # (Refresh button removed from UI; controller may trigger reloads programmatically)
        selector_row.addStretch()
        layout.addLayout(selector_row)

        # Table
        self.table = QTableWidget(0, 6)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.table.setHorizontalHeaderLabels(["Col1", "Col2", "Col3", "Col4", "Col5", "Actions"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)

        # Apply light grey header and row styling to match app tables
        try:
            self.table.setStyleSheet('''
                QTableWidget { background-color: white; alternate-background-color: #f7f9fc; gridline-color: #edf0f5; }
                QHeaderView::section { background-color: #f3f4f6; color: #374151; padding: 8px; font-weight:600; border-bottom: 1px solid #e5e7eb; }
                QTableWidget::item { padding: 8px; }
            ''')
        except Exception:
            pass

        # hide the vertical header (row numbers) and make table look cleaner
        try:
            self.table.verticalHeader().setVisible(False)
        except Exception:
            pass

        layout.addWidget(self.table)

    def showEvent(self, ev):
        super().showEvent(ev)
        # Forward view shown event to controller
        try:
            if callable(self._on_view_shown):
                self._on_view_shown()
        except Exception:
            pass

    def schedule_sync(self, callback, delay_ms: int = 50):
        """Schedule a callback using QTimer.singleShot. Controllers call this helper to avoid importing QTimer."""
        try:
            QTimer.singleShot(delay_ms, callback)
        except Exception:
            try:
                callback()
            except Exception:
                pass

    # UI-only: populate table rows. Controller provides rows and column mapping.
    def set_table(self, columns, rows):
        """columns: list[str]
           rows: list[dict] - dict keys should match columns' keys or be accessed by index
        """
        try:
            self.table.clearContents()
            # remove 'id' from displayed columns (keep it in row dict for restore actions)
            display_columns = [c for c in (columns or []) if str(c).lower() != 'id']
            # Friendly header labels (e.g. 'user_name' -> 'User Name')
            pretty = [str(c).replace('_', ' ').title() for c in display_columns]
            headers = pretty + ["Actions"]
            # ensure column count exactly matches headers to avoid leftover columns from prior views
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)
            self.table.setRowCount(0)

            for r_idx, row in enumerate(rows):
                self.table.insertRow(r_idx)
                for c_idx, col in enumerate(display_columns):
                    val = row.get(col, '') if isinstance(row, dict) else ''
                    # Strip time portion from date/datetime strings for borrow_date/due_date
                    try:
                        if isinstance(val, str) and col in ('borrow_date', 'due_date'):
                            val = val[:10]
                        # also handle datetime objects if present
                        else:
                            from datetime import datetime, date
                            if isinstance(val, (datetime, date)) and col in ('borrow_date', 'due_date'):
                                val = val.strftime('%Y-%m-%d')
                    except Exception:
                        try:
                            val = str(val)[:10]
                        except Exception:
                            val = str(val or '')

                    item = QTableWidgetItem(str(val or ''))
                    item.setFlags(item.flags() ^ Qt.ItemFlag.ItemIsEditable)
                    self.table.setItem(r_idx, c_idx, item)

                # Actions column: Restore button centered in cell
                restore_btn = QPushButton("Restore")
                restore_btn.setProperty('archive_row', row)
                try:
                    restore_btn.setFixedHeight(32)
                    restore_btn.setFixedWidth(120)
                    restore_btn.setFont(QFont("Poppins", 9))
                    restore_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    restore_btn.setStyleSheet('''
                        QPushButton {
                            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:1 #15803d);
                            color: white;
                            border: none;
                            border-radius: 6px;
                            padding: 6px 10px;
                            font-weight: 600;
                        }
                        QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #15803d, stop:1 #0f5132); }
                    ''')
                except Exception:
                    pass

                # Increase row height so the button fits comfortably
                try:
                    self.table.setRowHeight(r_idx, 56)
                except Exception:
                    pass

                # Place button inside a centered container to align it in the column
                try:
                    from PyQt6.QtWidgets import QWidget as _W, QHBoxLayout as _H
                    container = _W()
                    layout = _H(container)
                    layout.setContentsMargins(0, 6, 0, 6)
                    layout.addStretch()
                    layout.addWidget(restore_btn)
                    layout.addStretch()
                    layout.setSpacing(6)
                    try:
                        self.table.setCellWidget(r_idx, len(display_columns), container)
                    except Exception:
                        try:
                            self.table.setCellWidget(r_idx, len(columns), container)
                        except Exception:
                            pass
                except Exception:
                    # fallback: set button directly
                    try:
                        self.table.setCellWidget(r_idx, len(display_columns), restore_btn)
                    except Exception:
                        try:
                            self.table.setCellWidget(r_idx, len(columns), restore_btn)
                        except Exception:
                            pass

                # forward clicks to assigned controller callback
                def _make_handler(r=row):
                    return lambda _, rr=r: self._call_restore(rr)

                try:
                    restore_btn.clicked.connect(_make_handler())
                except Exception:
                    pass

        except Exception:
            pass

    def _call_restore(self, row):
        try:
            if callable(self._on_restore_clicked):
                # include the currently selected archive type for controller context
                t = (self.selector.currentText() or '').strip()
                # row is the original dict supplied by controller
                try:
                    _id = int(row.get('id') or row.get('book_id') or row.get('record_id') or 0)
                except Exception:
                    _id = None
                self._on_restore_clicked(t, _id)
        except Exception:
            pass

    # small helpers to expose selection
    def current_type(self):
        try:
            return (self.selector.currentText() or '').strip()
        except Exception:
            return 'Genres'

    # ----------------- Message helpers (wrap QMessageBox) -----------------
    def show_error(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, title, message)
        except Exception:
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(None, title, message)
            except Exception:
                pass

    def show_warning(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, title, message)
        except Exception:
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.warning(None, title, message)
            except Exception:
                pass

    def show_info(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(self, title, message)
        except Exception:
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.information(None, title, message)
            except Exception:
                pass

    def show_yes_no(self, title: str, message: str) -> bool:
        try:
            from PyQt6.QtWidgets import QMessageBox
            res = QMessageBox.question(self, title, message, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            return res == QMessageBox.StandardButton.Yes
        except Exception:
            try:
                from PyQt6.QtWidgets import QMessageBox
                res = QMessageBox.question(None, title, message, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                return res == QMessageBox.StandardButton.Yes
            except Exception:
                return False
