#views/admin_Archive_view.py

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame,
    QHeaderView, QGraphicsDropShadowEffect
)


class AdminArchiveView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #f7f9fc; font-family: Poppins, Arial;")

        self._on_view_shown = lambda: None

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(12)

        header_row = QHBoxLayout()
        icon_label = QLabel("🗄️")
        icon_label.setFont(QFont("Poppins", 22))
        title_label = QLabel("Archived Users")
        title_label.setFont(QFont("Poppins", 20, QFont.Weight.Bold))
        header_row.addWidget(icon_label)
        header_row.addWidget(title_label)
        header_row.addStretch()

        self.main_layout.addLayout(header_row)

        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)
        table_frame.setStyleSheet("background-color: white; border: 1px solid #e5e7eb; border-radius: 12px;")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 30))
        table_frame.setGraphicsEffect(shadow)

        self.archive_table = QTableWidget(0, 3)
        self.archive_table.setHorizontalHeaderLabels(["Name", "Email", "Actions"])
        self.archive_table.verticalHeader().setVisible(False)
        self.archive_table.setShowGrid(False)
        self.archive_table.setEditTriggers(self.archive_table.EditTrigger.NoEditTriggers)

        self.archive_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #f7f9fc;
                border: none;
                gridline-color: #edf0f5;
            }
            QTableWidget::item {
                background-color: white;
                border: none;
                padding: 10px 8px;
                color: #0f172a;
            }
            QTableWidget::item:hover {
                background-color: #F3F4F6;
            }
            QTableWidget::item:alternate {
                background-color: #f2f8ff;
            }
            QHeaderView::section {
                background-color: #f3f4f6;
                color: #374151;
                border: none;
                padding: 12px 8px;
                font: bold 11pt "Poppins";
                text-align: left;
                border-bottom: 1px solid #e5e7eb;
            }
        """)

        header = self.archive_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.archive_table.setColumnWidth(2, 260)

        table_layout.addWidget(self.archive_table)
        self.main_layout.addWidget(table_frame)

        self._all_archives = []
        self._page_size = 20
        self._current_page = 1

        pagination_row = QHBoxLayout()
        pagination_row.setSpacing(8)
        pagination_row.addStretch()

        self.prev_page_btn = QPushButton("◄")
        self.prev_page_btn.setFixedSize(40, 32)
        self.prev_page_btn.setEnabled(False)

        self.page_label = QLabel("Page 0 of 0")
        self.page_label.setFont(QFont("Poppins", 10))
        self.page_label.setStyleSheet("color: #374151; padding: 0 12px;")

        self.next_page_btn = QPushButton("►")
        self.next_page_btn.setFixedSize(40, 32)
        self.next_page_btn.setEnabled(False)

        for btn in (self.prev_page_btn, self.next_page_btn):
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

        pagination_row.addWidget(self.prev_page_btn)
        pagination_row.addWidget(self.page_label)
        pagination_row.addWidget(self.next_page_btn)
        pagination_row.addStretch()

        self.main_layout.addLayout(pagination_row)

        self.prev_page_btn.clicked.connect(self._prev_page)
        self.next_page_btn.clicked.connect(self._next_page)

        try:
            self.archive_table.verticalHeader().setDefaultSectionSize(56)
        except Exception:
            pass

        self._on_restore_clicked = lambda archive_id: None
        self._on_delete_clicked = lambda archive_id: None

    def set_archives(self, rows):
        """Set archives - COMPLETELY REPLACE DATA"""
        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> Archive VIEW: set_archives called with {len(rows)} rows\n')
                    _f.write(f'>>> Archive VIEW: BEFORE - _all_archives has {len(self._all_archives)} items\n')
            except Exception:
                pass

            self._all_archives = []                
            self._all_archives = list(rows or [])   
            self._current_page = 1

            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> Archive VIEW: AFTER - _all_archives has {len(self._all_archives)} items\n')
                    for idx, ar in enumerate(self._all_archives):
                        _f.write(f'    [{idx}] ID: {ar.get("id")}, Name: {ar.get("name")}\n')
            except Exception:
                pass

            self._refresh_table()

        except Exception as e:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> ERROR in Archive VIEW set_archives: {e}\n')
                    import traceback
                    _f.write(traceback.format_exc())
            except Exception:
                pass

    def _refresh_table(self):
        """Refresh table display - COMPLETE REDRAW"""
        try:
            total = len(self._all_archives)

            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> Archive VIEW: _refresh_table with {total} total archives, page {self._current_page}\n')
            except Exception:
                pass

            start = (self._current_page - 1) * self._page_size
            end = min(start + self._page_size, total)
            page = self._all_archives[start:end]

            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> Archive VIEW: Displaying items {start} to {end} ({len(page)} items)\n')
            except Exception:
                pass

            try:
                old_rows = self.archive_table.rowCount()
                for i in range(old_rows):
                    try:
                        w = self.archive_table.cellWidget(i, 2)
                        if w is not None:
                            w.setParent(None)
                            w.deleteLater()
                            self.archive_table.removeCellWidget(i, 2)
                            self.archive_table.removeCellWidget(i, 2)
                    except Exception:
                        pass
                self.archive_table.clearContents()
                self.archive_table.setRowCount(0)
            except Exception:
                pass

            self.archive_table.setRowCount(len(page))

            for r, ar in enumerate(page):
                name_item = QTableWidgetItem(ar.get('name', '') or '')
                email_item = QTableWidgetItem(ar.get('email', '') or '')
                self.archive_table.setItem(r, 0, name_item)
                self.archive_table.setItem(r, 1, email_item)

                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(6, 6, 6, 6)
                actions_layout.setSpacing(10)
                try:
                    actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                except Exception:
                    pass

                restore_btn = QPushButton("Restore")
                restore_btn.setFixedSize(140, 36)
                restore_btn.setFont(QFont("Poppins", 10))
                restore_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                restore_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                restore_btn.setStyleSheet("""
                    QPushButton {
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:1 #15803d);
                        color: white;
                        border: none;
                        border-radius: 8px;
                        font-weight: 700;
                        outline: none;
                    }
                    QPushButton:hover {
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #13863e, stop:1 #116c33);
                    }
                    QPushButton:focus { outline: none; }
                """)

                archive_id = ar.get('id')
                restore_btn.clicked.connect(lambda checked=False, a=archive_id: self._on_restore_clicked(a))

                actions_layout.addWidget(restore_btn)

                try:
                    self.archive_table.setRowHeight(r, 56)
                except Exception:
                    pass

                self.archive_table.setCellWidget(r, 2, actions_widget)

            total_pages = max(1, (total + self._page_size - 1) // self._page_size)
            try:
                self.page_label.setText(f"Page {self._current_page} of {total_pages}")
                self.prev_page_btn.setEnabled(self._current_page > 1)
                self.next_page_btn.setEnabled(self._current_page < total_pages)
            except Exception:
                pass

            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('>>> Archive VIEW: Table refreshed successfully\n')
            except Exception:
                pass

        except Exception as e:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'>>> ERROR in Archive VIEW _refresh_table: {e}\n')
                    import traceback
                    _f.write(traceback.format_exc())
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

    def go_to_last_page(self):
        """Show last page so newly archived users are visible."""
        try:
            total = len(self._all_archives)
            total_pages = max(1, (total + self._page_size - 1) // self._page_size)
            self._current_page = total_pages
            self._refresh_table()
        except Exception:
            pass

    def remove_archive_by_id(self, archive_id):
        """Remove archive - NOT USED IN DATABASE-FIRST APPROACH"""
        try:
            before = len(self._all_archives)
            self._all_archives = [a for a in self._all_archives if a.get('id') != archive_id]
            if len(self._all_archives) != before:
                total = len(self._all_archives)
                total_pages = max(1, (total + self._page_size - 1) // self._page_size)
                if self._current_page > total_pages:
                    self._current_page = total_pages
                self._refresh_table()
        except Exception:
            pass

    def add_archive_row(self, archive_row):
        """Add archive - NOT USED IN DATABASE-FIRST APPROACH"""
        try:
            if archive_row is None:
                return
            self._all_archives.append(archive_row)
            try:
                self.go_to_last_page()
            except Exception:
                self._refresh_table()
        except Exception:
            pass

    def showEvent(self, event):
        super().showEvent(event)
        try:
            self._on_view_shown()
        except Exception:
            pass

    def schedule_sync(self, callback, delay_ms=100):
        """Schedule a callback after `delay_ms` milliseconds using QTimer.

        Controllers should call this instead of importing PyQt/QTimer.
        """
        try:
            QTimer.singleShot(delay_ms, callback)
        except Exception:
            try:
                callback()
            except Exception:
                pass

    def show_error(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, title, message)
        except Exception:
            try:
                print(f"ERROR: {title}: {message}")
            except Exception:
                pass

    def show_warning(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, title, message)
        except Exception:
            try:
                print(f"WARNING: {title}: {message}")
            except Exception:
                pass

    def show_info(self, title: str, message: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(self, title, message)
        except Exception:
            try:
                print(f"INFO: {title}: {message}")
            except Exception:
                pass
