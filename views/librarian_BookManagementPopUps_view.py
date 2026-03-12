#librarian_BookManagementPopUps_view.py

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFormLayout, QComboBox, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from views import style_combobox

# ================================================================
# BASE POPUP STYLE
# ================================================================
POPUP_STYLE = """
QDialog { background-color: #f7f9fc; }
QLabel { color: #374151; font-family: Poppins; }
QLineEdit, QComboBox, QSpinBox { 
    border: 1px solid #d1d5db; 
    border-radius: 6px; 
    padding: 8px; 
    font-family: Poppins;
    background-color: white;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border: 2px solid #0d6efd; }
QComboBox::drop-down { border: none; }
QComboBox::down-arrow { image: url(down_arrow.png); width: 12px; height: 12px; }
QPushButton { 
    border: none; 
    border-radius: 6px; 
    padding: 10px 20px;
    font-family: Poppins;
    font-weight: bold;
}
"""


# ================================================================
# ADD BOOK POPUP
# ================================================================
class AddBookPopup(QDialog):
    def __init__(self, genres, shelf_marks, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Book")
        self.setFixedSize(500, 480)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("📚 Add New Book")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(12)

        # Book Title
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter book title")
        form.addRow("Book Title:*", self.title_input)

        # Author
        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Enter author name")
        form.addRow("Author:*", self.author_input)

        # Genre Dropdown
        self.genre_combo = QComboBox()
        self.genre_combo.addItem("-- Select Genre --", None)
        for genre in genres:
            self.genre_combo.addItem(genre['genre_name'], genre['id'])
        try:
            style_combobox(self.genre_combo)
        except Exception:
            pass
        form.addRow("Genre:*", self.genre_combo)

        # Shelf Mark Dropdown
        self.shelf_mark_combo = QComboBox()
        self.shelf_mark_combo.addItem("-- Select Shelf Location --", None)
        for shelf in shelf_marks:
            self.shelf_mark_combo.addItem(shelf['location_display'], shelf['id'])
        try:
            style_combobox(self.shelf_mark_combo)
        except Exception:
            pass
        form.addRow("Shelf Location:*", self.shelf_mark_combo)

        # Quantity Spinbox
        self.quantity_spinbox = QSpinBox()
        self.quantity_spinbox.setMinimum(1)
        self.quantity_spinbox.setMaximum(9999)
        self.quantity_spinbox.setValue(1)
        form.addRow("Quantity:*", self.quantity_spinbox)

        layout.addLayout(form)

        # Info label
        info = QLabel("* Required fields")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("💾 Save Book")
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
            'title': self.title_input.text().strip(),
            'author': self.author_input.text().strip(),
            'genre_id': self.genre_combo.currentData(),
            'shelf_mark_id': self.shelf_mark_combo.currentData(),
            'quantity': self.quantity_spinbox.value()
        }


# ================================================================
# EDIT BOOK POPUP
# ================================================================
class EditBookPopup(QDialog):
    def __init__(self, book_data, genres, shelf_marks, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Book")
        self.setFixedSize(500, 480)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title = QLabel("Edit Book Details")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0d6efd;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(12)

        # Book Title
        self.title_input = QLineEdit()
        self.title_input.setText(book_data.get('title', ''))
        self.title_input.setPlaceholderText("Enter book title")
        form.addRow("Book Title:*", self.title_input)

        # Author
        self.author_input = QLineEdit()
        self.author_input.setText(book_data.get('author', ''))
        self.author_input.setPlaceholderText("Enter author name")
        form.addRow("Author:*", self.author_input)

        # Genre Dropdown
        self.genre_combo = QComboBox()
        self.genre_combo.addItem("-- Select Genre --", None)
        current_genre_id = book_data.get('genre_id')
        for genre in genres:
            self.genre_combo.addItem(genre['genre_name'], genre['id'])
            if genre['id'] == current_genre_id:
                self.genre_combo.setCurrentText(genre['genre_name'])
        try:
            style_combobox(self.genre_combo)
        except Exception:
            pass
        form.addRow("Genre:*", self.genre_combo)

        # Shelf Mark Dropdown
        self.shelf_mark_combo = QComboBox()
        self.shelf_mark_combo.addItem("-- Select Shelf Location --", None)
        current_shelf_id = book_data.get('shelf_mark_id')
        for shelf in shelf_marks:
            self.shelf_mark_combo.addItem(shelf['location_display'], shelf['id'])
            if shelf['id'] == current_shelf_id:
                self.shelf_mark_combo.setCurrentText(shelf['location_display'])
        try:
            style_combobox(self.shelf_mark_combo)
        except Exception:
            pass
        form.addRow("Shelf Location:*", self.shelf_mark_combo)

        # Quantity Spinbox
        self.quantity_spinbox = QSpinBox()
        self.quantity_spinbox.setMinimum(1)
        self.quantity_spinbox.setMaximum(9999)
        self.quantity_spinbox.setValue(book_data.get('quantity', 1))
        form.addRow("Quantity:*", self.quantity_spinbox)

        layout.addLayout(form)

        # Info label
        info = QLabel("* Required fields")
        info.setFont(QFont("Poppins", 9))
        info.setStyleSheet("color: #6b7280; font-style: italic;")
        layout.addWidget(info)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.save_btn = QPushButton("Update Book")
        self.save_btn.setStyleSheet("background-color: #0d6efd; color: white;")

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white;")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_input_data(self):
        return {
            'title': self.title_input.text().strip(),
            'author': self.author_input.text().strip(),
            'genre_id': self.genre_combo.currentData(),
            'shelf_mark_id': self.shelf_mark_combo.currentData(),
            'quantity': self.quantity_spinbox.value()
        }


# ================================================================
# CONFIRM DELETE POPUP
# ================================================================
class ConfirmDeleteBookPopup(QDialog):
    def __init__(self, book_title="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirm Delete")
        self.setFixedSize(450, 200)
        self.setStyleSheet(POPUP_STYLE)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)

        # Header row: warning icon + title
        header_row = QHBoxLayout()
        header_row.setSpacing(12)
        header_row.addStretch()

        icon_label = QLabel("⚠️")
        icon_label.setFont(QFont("Poppins", 28))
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

        # Book title display (optional)
        if book_title:
            book_label = QLabel(f'"{book_title}"')
            book_label.setFont(QFont("Poppins", 11))
            book_label.setStyleSheet("color: #374151; font-style: italic;")
            book_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(book_label)

        info = QLabel("Are you sure you want to delete this record?\nThis action cannot be undone.")
        info.setFont(QFont("Poppins", 10))
        info.setStyleSheet("color: #374151;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        # Buttons row: big red DELETE (left) and grey CANCEL (right)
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