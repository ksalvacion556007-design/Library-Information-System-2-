#librarian_BookClassification_view.py

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QFrame, QTabWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QHeaderView, QGraphicsDropShadowEffect
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QMessageBox
from views import style_action_button


class SelectableTable(QTableWidget):
    def mousePressEvent(self, event):
        try:
            gp = event.globalPosition().toPoint()
            vp_pos = self.viewport().mapFromGlobal(gp)
            index = self.indexAt(vp_pos)
        except Exception:
            index = self.indexAt(event.pos())

        if index.isValid():
            try:
                # use QModelIndex selection check which is more reliable
                if self.selectionModel().isSelected(index):
                    self.clearSelection()
                    return
            except Exception:
                pass

        super().mousePressEvent(event)


class LibrarianBookClassificationView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Global styling for this view including table header/grid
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
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # Header
        header = QLabel("🗂️ Book Classification Management")
        header.setAlignment(Qt.AlignmentFlag.AlignLeft)
        header.setFont(QFont("Poppins", 22, QFont.Weight.Bold))
        header.setStyleSheet("color: #1f2937;")
        self.main_layout.addWidget(header)

        # Tab Widget for Genres and Shelf Marks
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont("Poppins", 10))
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #e5e7eb; border-radius: 12px; background: white; }
            QTabBar::tab { background: #f3f4f6; color: #374151; padding: 10px 20px; border: 1px solid #e5e7eb; border-bottom: none; border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 2px; }
            QTabBar::tab:selected { background: white; color: #0d6efd; font-weight: bold; }
            QTabBar::tab:hover { background: #e5e7eb; }
        """)

        # ==================== GENRES TAB ====================
        self.genres_tab = QWidget()
        genres_layout = QVBoxLayout(self.genres_tab)
        genres_layout.setContentsMargins(15, 15, 15, 15)
        genres_layout.setSpacing(12)

        # Genres header label
        genres_label = QLabel("Manage Book Genres")
        genres_label.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        genres_label.setStyleSheet("color: #374151;")
        genres_layout.addWidget(genres_label)

        # Genres action row
        genres_action_row = QHBoxLayout()
        genres_action_row.setSpacing(10)
        self.add_genre_btn = QPushButton("➕ Add Genre")
        self.add_genre_btn.setFixedHeight(36)
        self.add_genre_btn.setFont(QFont("Poppins", 10))
        try:
            style_action_button(self.add_genre_btn, role='add')
        except Exception:
            pass
        try:
            self.add_genre_btn.setStyleSheet('''
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d6efd, stop:1 #0a58ca);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 14px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0a58ca, stop:1 #084bb0);
                }
            ''')
        except Exception:
            pass
        genres_action_row.addWidget(self.add_genre_btn)
        genres_action_row.addStretch()
        genres_layout.addLayout(genres_action_row)

        # Genres table frame
        genres_table_frame = QFrame()
        genres_table_layout = QVBoxLayout(genres_table_frame)
        genres_table_layout.setContentsMargins(0, 0, 0, 0)
        genres_table_frame.setStyleSheet("background-color: white; border: 1px solid #e5e7eb; border-radius: 12px;")
        shadow1 = QGraphicsDropShadowEffect()
        shadow1.setBlurRadius(20)
        shadow1.setXOffset(0)
        shadow1.setYOffset(6)
        shadow1.setColor(QColor(0, 0, 0, 36))
        genres_table_frame.setGraphicsEffect(shadow1)

        self.genres_table = SelectableTable(0, 2)
        self.genres_table.setHorizontalHeaderLabels(["ID", "Genre Name"])
        self.genres_table.setSelectionBehavior(self.genres_table.SelectionBehavior.SelectRows)
        self.genres_table.setSelectionMode(self.genres_table.SelectionMode.SingleSelection)
        self.genres_table.setStyleSheet("""
            QTableWidget { background-color: transparent; alternate-background-color: #f5f9ff; gridline-color: #edf0f5; }
            QTableWidget::item:selected { background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #dbeeff, stop:1 #bcd9ff); color: #0b1724; }
            QHeaderView::section { background-color: #e6f0ff; color: #0d6efd; border-right: 1px solid #edf0f5; border-bottom: 1px solid #d1e7ff; padding: 8px; font: 11pt "Poppins"; }
        """)
        self.genres_table.setAlternatingRowColors(True)
        # Show gridlines so column dividers align with header sections
        self.genres_table.setShowGrid(True)
        try:
            self.genres_table.setGridStyle(Qt.PenStyle.SolidLine)
        except Exception:
            pass
        self.genres_table.verticalHeader().setVisible(False)
        header1 = self.genres_table.horizontalHeader()
        # Give the ID column a larger fixed minimum width and let the second column stretch
        try:
            header1.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
            header1.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            self.genres_table.setColumnWidth(0, 180)
            self.genres_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            # Prevent last-section special stretching so columns divide space predictably
            header1.setStretchLastSection(False)
            # Hide the internal ID column from the user-facing table
            try:
                self.genres_table.setColumnHidden(0, True)
            except Exception:
                pass
        except Exception:
            pass
        self.genres_table.setEditTriggers(self.genres_table.EditTrigger.NoEditTriggers)
        genres_table_layout.addWidget(self.genres_table)
        genres_layout.addWidget(genres_table_frame)

        # Genres bottom actions
        genres_bottom_row = QHBoxLayout()
        genres_bottom_row.setSpacing(10)
        self.edit_genre_btn = QPushButton("📝 Edit Selected")
        self.delete_genre_btn = QPushButton("🗑 Delete Selected")
        for btn in (self.edit_genre_btn, self.delete_genre_btn):
            btn.setFixedHeight(36)
            btn.setFont(QFont("Poppins", 10))
            btn.setStyleSheet("""
                QPushButton { border: none; border-radius: 8px; padding: 8px 14px; }
                QPushButton:disabled { background-color: #e5e7eb; color: #9ca3af; }
                QPushButton:enabled { background-color: #0d6efd; color: white; }
                QPushButton:enabled:hover { background-color: #0a58ca; }
            """)
            btn.setEnabled(False)
        genres_bottom_row.addWidget(self.edit_genre_btn)
        genres_bottom_row.addWidget(self.delete_genre_btn)
        genres_bottom_row.addStretch()
        genres_layout.addLayout(genres_bottom_row)

        # ==================== SHELF MARKS TAB ====================
        self.shelf_marks_tab = QWidget()
        shelf_layout = QVBoxLayout(self.shelf_marks_tab)
        shelf_layout.setContentsMargins(15, 15, 15, 15)
        shelf_layout.setSpacing(12)

        # Shelf marks header label
        shelf_label = QLabel("Manage Shelf Marks (Aisle, Section, Shelf)")
        shelf_label.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        shelf_label.setStyleSheet("color: #374151;")
        shelf_layout.addWidget(shelf_label)

        # Shelf marks action row
        shelf_action_row = QHBoxLayout()
        shelf_action_row.setSpacing(10)
        self.add_shelf_btn = QPushButton("➕ Add Shelf Mark")
        self.add_shelf_btn.setFixedHeight(36)
        self.add_shelf_btn.setFont(QFont("Poppins", 10))
        try:
            style_action_button(self.add_shelf_btn, role='add')
        except Exception:
            pass
        try:
            self.add_shelf_btn.setStyleSheet('''
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d6efd, stop:1 #0a58ca);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 14px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0a58ca, stop:1 #084bb0);
                }
            ''')
        except Exception:
            pass
        shelf_action_row.addWidget(self.add_shelf_btn)
        shelf_action_row.addStretch()
        shelf_layout.addLayout(shelf_action_row)

        # Shelf marks table frame
        shelf_table_frame = QFrame()
        shelf_table_layout = QVBoxLayout(shelf_table_frame)
        shelf_table_layout.setContentsMargins(0, 0, 0, 0)
        shelf_table_frame.setStyleSheet("background-color: white; border: 1px solid #e5e7eb; border-radius: 12px;")
        shadow2 = QGraphicsDropShadowEffect()
        shadow2.setBlurRadius(20)
        shadow2.setXOffset(0)
        shadow2.setYOffset(6)
        shadow2.setColor(QColor(0, 0, 0, 36))
        shelf_table_frame.setGraphicsEffect(shadow2)

        self.shelf_marks_table = SelectableTable(0, 4)
        self.shelf_marks_table.setHorizontalHeaderLabels(["ID", "Aisle", "Section", "Shelf"])
        self.shelf_marks_table.setSelectionBehavior(self.shelf_marks_table.SelectionBehavior.SelectRows)
        self.shelf_marks_table.setSelectionMode(self.shelf_marks_table.SelectionMode.SingleSelection)
        self.shelf_marks_table.setStyleSheet("""
            QTableWidget { background-color: transparent; alternate-background-color: #f5f9ff; gridline-color: #edf0f5; }
            QTableWidget::item:selected { background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #dbeeff, stop:1 #bcd9ff); color: #0b1724; }
            QHeaderView::section { background-color: #e6f0ff; color: #0d6efd; border-right: 1px solid #edf0f5; border-bottom: 1px solid #d1e7ff; padding: 8px; font: 11pt "Poppins"; }
        """)
        self.shelf_marks_table.setAlternatingRowColors(True)
        # Show gridlines so column dividers align with header sections
        self.shelf_marks_table.setShowGrid(True)
        try:
            self.shelf_marks_table.setGridStyle(Qt.PenStyle.SolidLine)
        except Exception:
            pass
        self.shelf_marks_table.verticalHeader().setVisible(False)
        header2 = self.shelf_marks_table.horizontalHeader()
        header2.setStretchLastSection(True)
        header2.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header2.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header2.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header2.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        try:
            self.shelf_marks_table.setColumnWidth(0, 80)
            header2.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            # Hide internal ID column from the user-facing table while keeping it
            # available programmatically for controllers that rely on it.
            try:
                self.shelf_marks_table.setColumnHidden(0, True)
            except Exception:
                pass
        except Exception:
            pass
        self.shelf_marks_table.setEditTriggers(self.shelf_marks_table.EditTrigger.NoEditTriggers)
        shelf_table_layout.addWidget(self.shelf_marks_table)
        shelf_layout.addWidget(shelf_table_frame)

        # Shelf marks bottom actions
        shelf_bottom_row = QHBoxLayout()
        shelf_bottom_row.setSpacing(10)
        self.edit_shelf_btn = QPushButton("📝 Edit Selected")
        self.delete_shelf_btn = QPushButton("🗑 Delete Selected")
        for btn in (self.edit_shelf_btn, self.delete_shelf_btn):
            btn.setFixedHeight(36)
            btn.setFont(QFont("Poppins", 10))
            btn.setStyleSheet("""
                QPushButton { border: none; border-radius: 8px; padding: 8px 14px; }
                QPushButton:disabled { background-color: #e5e7eb; color: #9ca3af; }
                QPushButton:enabled { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d6efd, stop:1 #0a58ca); color: white; }
                QPushButton:enabled:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0a58ca, stop:1 #084bb0); }
            """)
            btn.setEnabled(False)
        shelf_bottom_row.addWidget(self.edit_shelf_btn)
        shelf_bottom_row.addWidget(self.delete_shelf_btn)
        shelf_bottom_row.addStretch()
        shelf_layout.addLayout(shelf_bottom_row)

        # Add tabs to tab widget
        self.tab_widget.addTab(self.genres_tab, "📚 Genres")
        self.tab_widget.addTab(self.shelf_marks_tab, "📍 Shelf Marks")
        self.main_layout.addWidget(self.tab_widget)

    # ==================== GENRES METHODS ====================
    def set_genres(self, genres):
        """Populate the genres table with a list of genre dicts."""
        try:
            self.genres_table.setRowCount(0)
            for row_idx, genre in enumerate(genres or []):
                self.genres_table.insertRow(row_idx)
                # Align with model using 'id' for genres primary key
                self.genres_table.setItem(row_idx, 0, QTableWidgetItem(str(genre.get('id', genre.get('genre_id', '')))))
                self.genres_table.setItem(row_idx, 1, QTableWidgetItem(genre.get('genre_name', '') or ''))
        except Exception:
            pass

    # ==================== SHELF MARKS METHODS ====================
    def set_shelf_marks(self, shelf_marks):
        """Populate the shelf marks table with a list of shelf mark dicts."""
        try:
            self.shelf_marks_table.setRowCount(0)
            for row_idx, mark in enumerate(shelf_marks or []):
                self.shelf_marks_table.insertRow(row_idx)
                self.shelf_marks_table.setItem(row_idx, 0, QTableWidgetItem(str(mark.get('id', ''))))
                self.shelf_marks_table.setItem(row_idx, 1, QTableWidgetItem(mark.get('aisle', '') or ''))
                self.shelf_marks_table.setItem(row_idx, 2, QTableWidgetItem(mark.get('section', '') or ''))
                self.shelf_marks_table.setItem(row_idx, 3, QTableWidgetItem(mark.get('shelf', '') or ''))
        except Exception:
            pass

    # ----------------------
    # UI message helpers
    # ----------------------
    def show_warning(self, title: str, message: str):
        try:
            QMessageBox.warning(self, title, message)
        except Exception:
            pass

    def show_information(self, title: str, message: str):
        try:
            QMessageBox.information(self, title, message)
        except Exception:
            pass

    def ask_confirm(self, title: str, message: str) -> bool:
        try:
            res = QMessageBox.question(self, title, message, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            return res == QMessageBox.StandardButton.Yes
        except Exception:
            return False

# ================================================================
# END OF FILE
# ================================================================