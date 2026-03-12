#librarian_ClassificationPopUps_view.py

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFormLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# ================================================================
# BASE POPUP STYLE
# ================================================================
POPUP_STYLE = """
QDialog { background-color: #f7f9fc; }
QLabel { color: #374151; font-family: Poppins; }
QLineEdit { 
    border: 1px solid #d1d5db; 
    border-radius: 6px; 
    padding: 8px; 
    font-family: Poppins;
    background-color: white;
}
QLineEdit:focus { border: 2px solid #0d6efd; }
QPushButton { 
    border: none; 
    border-radius: 6px; 
    padding: 10px 20px;
    font-family: Poppins;
    font-weight: bold;
}
"""


# ================================================================
# ADD GENRE POPUP
# ================================================================
class AddGenrePopup(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Genre")
        self.setFixedSize(400, 180)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Title
        title = QLabel("Add New Book Genre")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(10)

        self.genre_name_input = QLineEdit()
        self.genre_name_input.setPlaceholderText("Enter genre name (e.g., Fiction, Non-Fiction)")
        form.addRow("Genre Name:", self.genre_name_input)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("💾 Save")
        self.save_btn.setStyleSheet("background-color: #16a34a; color: white;")

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 6px; padding: 6px 10px; font-weight: 600; }
            QPushButton:hover { background-color: #d1d5db; }
        """)
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_input_data(self):
        return {
            'genre_name': self.genre_name_input.text().strip()
        }


# ================================================================
# EDIT GENRE POPUP
# ================================================================
class EditGenrePopup(QDialog):
    def __init__(self, genre_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Genre")
        self.setFixedSize(400, 180)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Title
        title = QLabel("Edit Book Genre")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(10)

        self.genre_name_input = QLineEdit()
        self.genre_name_input.setText(genre_data.get('genre_name', ''))
        self.genre_name_input.setPlaceholderText("Enter genre name")
        form.addRow("Genre Name:", self.genre_name_input)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("Update")
        self.save_btn.setStyleSheet("background-color: #0d6efd; color: white;")

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #6b7280; color: white;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_input_data(self):
        return {
            'genre_name': self.genre_name_input.text().strip()
        }


# ================================================================
# ADD SHELF MARK POPUP
# ================================================================
class AddShelfMarkPopup(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Shelf Mark")
        self.setFixedSize(450, 280)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Title
        title = QLabel("Add New Shelf Mark")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(10)

        self.aisle_input = QLineEdit()
        self.aisle_input.setPlaceholderText("e.g., Aisle 1")
        form.addRow("Aisle:", self.aisle_input)

        self.section_input = QLineEdit()
        self.section_input.setPlaceholderText("e.g., Section A")
        form.addRow("Section:", self.section_input)

        self.shelf_input = QLineEdit()
        self.shelf_input.setPlaceholderText("e.g., Shelf 1")
        form.addRow("Shelf:", self.shelf_input)

        layout.addLayout(form)

        # Info label
        info = QLabel("💡 Enter the physical location details for the book shelf")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("💾 Save")
        self.save_btn.setStyleSheet("background-color: #16a34a; color: white;")

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_input_data(self):
        return {
            'aisle': self.aisle_input.text().strip(),
            'section': self.section_input.text().strip(),
            'shelf': self.shelf_input.text().strip()
        }


# ================================================================
# EDIT SHELF MARK POPUP
# ================================================================
class EditShelfMarkPopup(QDialog):
    def __init__(self, shelf_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Shelf Mark")
        self.setFixedSize(450, 280)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Title
        title = QLabel("Edit Shelf Mark")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(10)

        self.aisle_input = QLineEdit()
        self.aisle_input.setText(shelf_data.get('aisle', ''))
        self.aisle_input.setPlaceholderText("e.g., Aisle 1")
        form.addRow("Aisle:", self.aisle_input)

        self.section_input = QLineEdit()
        self.section_input.setText(shelf_data.get('section', ''))
        self.section_input.setPlaceholderText("e.g., Section A")
        form.addRow("Section:", self.section_input)

        self.shelf_input = QLineEdit()
        self.shelf_input.setText(shelf_data.get('shelf', ''))
        self.shelf_input.setPlaceholderText("e.g., Shelf 1")
        form.addRow("Shelf:", self.shelf_input)

        layout.addLayout(form)

        # Info label
        info = QLabel("💡 Update the physical location details for the book shelf")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("Update")
        self.save_btn.setStyleSheet("background-color: #0d6efd; color: white;")

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_input_data(self):
        return {
            'aisle': self.aisle_input.text().strip(),
            'section': self.section_input.text().strip(),
            'shelf': self.shelf_input.text().strip()
        }


# ================================================================
# CONFIRM DELETE POPUP
# ================================================================
class ConfirmDeletePopup(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirm Delete")
        self.setFixedSize(420, 200)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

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
        layout.addLayout(header_row)

        info = QLabel("Are you sure you want to delete this item?\nThis action cannot be undone.")
        info.setFont(QFont("Poppins", 10))
        info.setStyleSheet("color: #374151;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        # Buttons row: DELETE (red) and CANCEL (grey)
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
        layout.addLayout(btn_row)

# ================================================================
# END OF FILE
# ================================================================