#librarian_ManageBooks_view.py

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHBoxLayout
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt
from views import style_action_button


class SelectableTable(QTableWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(True)
        # Whole-row highlight
        self.setStyleSheet(
            """
            QTableWidget {
                background: #ffffff;
                alternate-background-color: #f7f9fc;
                gridline-color: #edf0f5;
            }
            QHeaderView::section {
                background: #eef3fb;
                padding: 8px 6px;
                border-right: 1px solid #edf0f5;
                border-bottom: 1px solid #edf0f5;
                font: 11pt "Poppins";
            }
            QTableWidget::item {
                padding: 4px;
            }
            QTableWidget::item:selected {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #e8f0ff, stop:1 #d7e7ff);
                color: #000000;
                outline: none;
            }
            QTableView::item:focus, QTableWidget::item:focus { outline: none; }
            """
        )

    def mousePressEvent(self, event):
        # Allow deselection by clicking the selected row
        idx = self.indexAt(event.pos())
        if idx.isValid():
            selected = self.selectionModel().isRowSelected(idx.row(), idx.parent())
            super().mousePressEvent(event)
            if selected:
                self.clearSelection()
        else:
            super().mousePressEvent(event)


class LibrarianManageBooksView(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("LibrarianManageBooksView")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("Manage Books")
        title.setFont(QFont("Poppins", 16))
        layout.addWidget(title)

        # Action buttons
        btn_row = QHBoxLayout()
        self.add_btn = QPushButton("Add Book")
        self.edit_btn = QPushButton("✏️ Edit Selected")
        self.delete_btn = QPushButton("🗑️ Delete Selected")
        for b in (self.add_btn, self.edit_btn, self.delete_btn):
            b.setFont(QFont("Poppins", 10))
            b.setFixedHeight(36)
        # Disabled color styles for edit/delete until selection
        self._set_button_state(self.edit_btn, enabled=False)
        self._set_button_state(self.delete_btn, enabled=False)

        btn_row.addWidget(self.add_btn)
        btn_row.addWidget(self.edit_btn)
        btn_row.addWidget(self.delete_btn)
        layout.addLayout(btn_row)

        # Books table
        self.table = SelectableTable(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Title", "Author", "Genre", "Shelf", "Qty"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.setShowGrid(True)
        # Prevent inline cell editing via double-click
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        # React to selection changes to color buttons
        self.table.itemSelectionChanged.connect(self._update_action_states)

    def set_books(self, rows):
        self.table.setRowCount(0)
        for r in rows:
            row_idx = self.table.rowCount()
            self.table.insertRow(row_idx)
            items = [
                str(r.get("book_id", "")),
                r.get("title", ""),
                r.get("author", ""),
                r.get("genre_name", ""),
                r.get("shelf_location", ""),
                str(r.get("quantity", "")),
            ]
            for col, text in enumerate(items):
                self.table.setItem(row_idx, col, QTableWidgetItem(text))

    def _set_button_state(self, button: QPushButton, enabled: bool):
        button.setEnabled(enabled)
        txt = (button.text() or "").lower()
        # Determine color by intent expressed in the button text
        if "delete" in txt or "cancel" in txt:
            color = "#dc2626"  # red
            hover = "#b91c1c"
        elif "add" in txt or txt.strip().startswith("➕") or "logout" in txt or txt.strip() == "yes":
            color = "#16a34a"  # green
            hover = "#15803d"
        elif "edit" in txt or "update" in txt or "save" in txt:
            color = "#0d6efd"  # blue
            hover = "#0a58ca"
        else:
            color = "#0d6efd"
            hover = "#0a58ca"

        if enabled:
            # Use centralized styling helper for enabled action buttons
            try:
                role = 'default'
                if 'delete' in txt or 'cancel' in txt:
                    role = 'delete'
                elif 'add' in txt or txt.strip().startswith('➕'):
                    role = 'add'
                elif 'edit' in txt or 'update' in txt or 'save' in txt:
                    role = 'update'
                style_action_button(button, role=role)
            except Exception:
                button.setStyleSheet(f"""
                    QPushButton {{ background-color: {color}; color: #fff; border-radius: 6px; }}
                    QPushButton:hover {{ background-color: {hover}; }}
                    """)
        else:
            button.setStyleSheet(
                """
                QPushButton { background-color: #d6dbe5; color: #7a8191; border-radius: 6px; }
                """
            )

    def _update_action_states(self):
        has_selection = len(self.table.selectedItems()) > 0
        self._set_button_state(self.edit_btn, enabled=has_selection)
        self._set_button_state(self.delete_btn, enabled=has_selection)
