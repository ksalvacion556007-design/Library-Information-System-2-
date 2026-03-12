#views/admin_ManageUsers_view.py


from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtWidgets import QHeaderView, QGraphicsDropShadowEffect
from PyQt6.QtWidgets import QFileDialog

from views import style_action_button


class AdminManageUsersView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #f7f9fc; font-family: Poppins, Arial;")

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.setSpacing(10)

        icon_label = QLabel("👥")
        icon_label.setFont(QFont("Poppins", 22))
        icon_label.setStyleSheet("color: #1f2937;")

        title_label = QLabel("Manage Users")
        title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title_label.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #1f2937;")

        header_row.addWidget(icon_label)
        header_row.addWidget(title_label)
        header_row.addStretch()
        self.main_layout.addLayout(header_row)

        action_row = QHBoxLayout()
        action_row.setSpacing(10)

        self.add_admin_btn = QPushButton("➕ Add Admin")
        self.add_librarian_btn = QPushButton("➕ Add Librarian")

        self.export_btn = QPushButton("⬇️ Export CSV")
        self.export_btn.setFixedHeight(36)
        self.export_btn.setFont(QFont("Poppins", 10))
        self.export_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd); color: white; border: none; border-radius: 8px; padding: 8px 14px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7); }
        """)

        self.import_btn = QPushButton("⬆️ Import CSV")
        self.import_btn.setFixedHeight(36)
        self.import_btn.setFont(QFont("Poppins", 10))
        self.import_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #d97706); color: white; border: none; border-radius: 8px; padding: 8px 14px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #b45309); }
        """)

        for btn in (self.add_admin_btn, self.add_librarian_btn):
            btn.setFixedHeight(36)
            btn.setFont(QFont("Poppins", 10))
            try:
                style_action_button(btn, role='add')
            except Exception:
                pass

        try:
            add_style = """
                QPushButton { border: none; border-radius: 8px; padding: 8px 14px; font-weight: 600; }
                QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:1 #15803d); color: white; }
                QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #13863e, stop:1 #116c33); }
                QPushButton:disabled { background-color: #d1d5db; color: #6b7280; }
            """
            self.add_admin_btn.setStyleSheet(add_style)
            self.add_librarian_btn.setStyleSheet(add_style)
        except Exception:
            pass

        action_row.addWidget(self.add_admin_btn)
        action_row.addWidget(self.add_librarian_btn)
        action_row.addWidget(self.export_btn)
        action_row.addWidget(self.import_btn)


        action_row.addStretch()
        self.main_layout.addLayout(action_row)

        table_frame = QFrame()
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)

        table_frame.setStyleSheet("background-color: white; border: 1px solid #e5e7eb; border-radius: 12px;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(0, 0, 0, 36))
        table_frame.setGraphicsEffect(shadow)

        self.users_table = QTableWidget(0, 4)
        self.users_table.setHorizontalHeaderLabels(["Name", "Email", "Role", "Actions"])
        self.users_table.setSelectionBehavior(self.users_table.SelectionBehavior.SelectRows)
        self.users_table.setSelectionMode(self.users_table.SelectionMode.NoSelection)
        self.users_table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.users_table.setStyleSheet("""
            QTableWidget { background-color: white; alternate-background-color: #f7f9fc; border: none; gridline-color: #edf0f5; }
            QTableWidget::item { background-color: white; border: none; padding: 10px 8px; color: #0f172a; }
            QTableWidget::item:hover { background-color: #F3F4F6; }
            QTableWidget::item:alternate { background-color: #f2f8ff; }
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

        self.users_table.setAlternatingRowColors(True)
        self.users_table.setShowGrid(False)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.horizontalHeader().setHighlightSections(False)

        header = self.users_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        try:
            header.setSortIndicatorShown(False)
        except Exception:
            pass

        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)

        self.users_table.setColumnWidth(2, 120)
        self.users_table.setColumnWidth(3, 320)

        self.users_table.setEditTriggers(self.users_table.EditTrigger.NoEditTriggers)
        self.users_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.users_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.users_table.verticalHeader().setDefaultSectionSize(60)

        table_layout.addWidget(self.users_table)
        self.main_layout.addWidget(table_frame)

        # ---------------- Pagination ----------------
        self._all_users = []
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

        self._on_edit_clicked = lambda user_id: None
        self._on_delete_clicked = lambda user_id: None

    def set_users(self, users):
        try:
            self._all_users = list(users or [])
            self._current_page = 1
            self._refresh_table()
        except Exception:
            pass

    def _refresh_table(self):
        try:
            total = len(self._all_users)
            total_pages = max(1, (total + self._page_size - 1) // self._page_size)

            if self._current_page < 1:
                self._current_page = 1
            if self._current_page > total_pages:
                self._current_page = total_pages

            start = (self._current_page - 1) * self._page_size
            end = min(start + self._page_size, total)
            page_items = self._all_users[start:end]

            try:
                old_rows = self.users_table.rowCount()
                for i in range(old_rows):
                    try:
                        w = self.users_table.cellWidget(i, 4)
                        if w is not None:
                            w.setParent(None)
                            w.deleteLater()
                            self.users_table.removeCellWidget(i, 4)
                    except Exception:
                        pass
                self.users_table.clearContents()
                self.users_table.setRowCount(0)
            except Exception:
                pass

            self.users_table.setRowCount(len(page_items))

            for row_idx, user in enumerate(page_items):
                name_text = (user.get('name', '') or '')
                try:
                    sf_id = user.get('student_faculty_id')
                    if sf_id:
                        name_text = f"{name_text} ({sf_id})"
                except Exception:
                    pass

                name_item = QTableWidgetItem(name_text)
                name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

                email_item = QTableWidgetItem(user.get('email', '') or '')
                email_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

                role_item = QTableWidgetItem((user.get('role', '') or '').strip())
                role_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

                self.users_table.setItem(row_idx, 0, name_item)
                self.users_table.setItem(row_idx, 1, email_item)
                self.users_table.setItem(row_idx, 2, role_item)

                actions_widget = QWidget()
                actions_widget.setStyleSheet("background-color: transparent; border: none;")
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(6, 6, 6, 6)
                actions_layout.setSpacing(12)
                actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)

                edit_btn = QPushButton("Edit")
                archive_btn = QPushButton("Delete")  

                btn_w, btn_h = 140, 36

                try:
                    edit_btn.setFixedSize(btn_w, btn_h)
                    edit_btn.setFont(QFont("Poppins", 10))
                    edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    edit_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                    edit_btn.setStyleSheet("""
                        QPushButton { border: none; border-radius: 8px; padding: 0px; font-weight: 700; }
                        QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0056b3, stop:1 #0d6efd); color: white; }
                        QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #004494, stop:1 #0b5ed7); }
                    """)
                except Exception:
                    pass

                try:
                    archive_btn.setFixedSize(btn_w, btn_h)
                    archive_btn.setFont(QFont("Poppins", 10))
                    archive_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    archive_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                    archive_btn.setStyleSheet("""
                        QPushButton { 
                            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #b91c1c);
                            color: white; 
                            border: none; 
                            border-radius: 8px; 
                            padding: 0px; 
                            font-weight: 700; 
                        }
                        QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #991b1b); }
                    """)
                except Exception:
                    pass

                edit_btn.clicked.connect(lambda checked, uid=user.get('id'): self._on_edit_clicked(uid))
                archive_btn.clicked.connect(lambda checked, uid=user.get('id'): self._on_delete_clicked(uid))

                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(archive_btn)

                self.users_table.setCellWidget(row_idx, 3, actions_widget)

                pass

            self.page_label.setText(f"Page {self._current_page} of {total_pages}")
            self.prev_page_btn.setEnabled(self._current_page > 1)
            self.next_page_btn.setEnabled(self._current_page < total_pages)

        except Exception as e:
            print(f"Error refreshing table: {e}")

    def _next_page(self):
        self._current_page += 1
        self._refresh_table()

    def _prev_page(self):
        self._current_page -= 1
        self._refresh_table()

    def _on_edit_clicked(self, user_id):
        pass

    def _on_delete_clicked(self, user_id):
        pass

    def get_user_by_id(self, user_id):
        try:
            for user in self._all_users:
                if user.get('id') == user_id:
                    return user
            return None
        except Exception:
            return None

    def go_to_last_page(self):
        try:
            total = len(self._all_users)
            total_pages = max(1, (total + self._page_size - 1) // self._page_size)
            self._current_page = total_pages
            self._refresh_table()
        except Exception:
            pass

    def add_user_row(self, user_row):
        """Add a restored user row to the view immediately (optimistic update)"""
        try:
            if not user_row:
                return
            user_id = user_row.get('id')
            existing = any(u.get('id') == user_id for u in self._all_users)

            if not existing:
                self._all_users.append(user_row)

                try:
                    self.go_to_last_page()
                except Exception:
                    self._refresh_table()
        except Exception:
            pass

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

    def schedule_sync(self, callback, delay_ms: int = 50):
        """Schedule a callback using QTimer.singleShot; controllers call this to avoid importing QTimer."""
        try:
            QTimer.singleShot(delay_ms, callback)
        except Exception:
            try:
                callback()
            except Exception:
                pass

    def get_save_filename(self, title: str = "Save File", default: str = "", file_filter: str = ""):
        """Show a save file dialog and return the selected filename (or None)."""
        try:
            filename, _ = QFileDialog.getSaveFileName(self, title, default, file_filter)
            return filename
        except Exception:
            try:
                filename, _ = QFileDialog.getSaveFileName(None, title, default, file_filter)
                return filename
            except Exception:
                return None

    def get_open_filename(self, title: str = "Open File", file_filter: str = ""):
        """Show an open file dialog and return the selected filename (or None)."""
        try:
            filename, _ = QFileDialog.getOpenFileName(self, title, "", file_filter)
            return filename
        except Exception:
            try:
                filename, _ = QFileDialog.getOpenFileName(None, title, "", file_filter)
                return filename
            except Exception:
                return None
