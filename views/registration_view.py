#registration_view.py

from PyQt6.QtWidgets import QWidget, QLabel, QLineEdit, QComboBox, QPushButton, QVBoxLayout, QScrollArea, QSizePolicy
from PyQt6.QtGui import QFont, QAction, QIcon, QPixmap, QPainter, QColor
from views import style_combobox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon


class RegistrationView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Library System - Registration")
        self.resize(700, 650)  # initial landscape size
        self.setMinimumSize(600, 550)  # prevents window from being too small
        self.setWindowIcon(QIcon("path/to/Picture1.ico"))  # replace with your logo file path
        self.setup_ui()
        # Ensure Year Level reflects current role on startup
        try:
            self._update_year_controls(self.role_combo.currentText())
            self.role_combo.currentTextChanged.connect(self._update_year_controls)
        except Exception:
            pass

    def setup_ui(self):
        font_family = "Poppins"
        self.setFont(QFont(font_family, 10))
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #e8f4f8, stop:0.5 #f5f9fc, stop:1 #e0f2f7);
            }
        """)

        # Scroll area for potential overflow
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        # Slightly reduced margins to give more horizontal space for inputs
        scroll_layout.setContentsMargins(40, 20, 40, 20)
        scroll.setWidget(scroll_content)

        # ----------------------------
        # Title
        # ----------------------------
        title = QLabel("Register Account")
        # Slightly smaller title to prevent wrapping on smaller windows
        title_font = QFont("Poppins", 36, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("""
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #0056b3, stop:1 #0d6efd);
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll_layout.addWidget(title)
        scroll_layout.addSpacing(25)

        # Functions to create styled label and input
        def create_label(text):
            lbl = QLabel(text)
            lbl.setStyleSheet("color: #2c3e50; font-weight: 500; margin-top: 8px;")
            lbl.setFont(QFont("Poppins", 11, QFont.Weight.Medium))
            return lbl

        def create_input():
            inp = QLineEdit()
            inp.setStyleSheet("""
                QLineEdit {
                    color: #2c3e50;
                    background-color: white;
                    border: 2px solid #e0e6ed;
                    padding: 10px 12px;
                    border-radius: 8px;
                }
                QLineEdit:focus {
                    border: 2px solid #0056b3;
                }
                QLineEdit:hover {
                    border: 2px solid #0d6efd;
                }
            """)
            inp.setFont(QFont("Poppins", 11))
            inp.setMinimumHeight(40)
            inp.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            return inp

        # ----------------------------
        # Form fields
        # ----------------------------
        self.role_label = create_label("Role:")
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Student", "Faculty"])
        self.role_combo.setStyleSheet("""
            QComboBox {
                color: #2c3e50;
                background-color: white;
                border: 2px solid #e0e6ed;
                padding: 10px 12px;
                border-radius: 8px;
                min-height: 20px;
            }
            QComboBox:hover {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
        """)
        self.role_combo.setFont(QFont("Poppins", 11))
        try:
            style_combobox(self.role_combo)
        except Exception:
            pass
        scroll_layout.addWidget(self.role_label)
        scroll_layout.addWidget(self.role_combo)

        self.name_label = create_label("Full Name:")
        self.name_input = create_input()
        scroll_layout.addWidget(self.name_label)
        scroll_layout.addWidget(self.name_input)

        self.email_label = create_label("Email:")
        self.email_input = create_input()
        scroll_layout.addWidget(self.email_label)
        scroll_layout.addWidget(self.email_input)

        self.id_label = create_label("Student/Faculty ID:")
        self.id_input = create_input()
        scroll_layout.addWidget(self.id_label)
        scroll_layout.addWidget(self.id_input)

        self.department_label = create_label("Department:")
        self.department_combo = QComboBox()
        self.department_combo.setStyleSheet("""
            QComboBox {
                color: #2c3e50;
                background-color: white;
                border: 2px solid #e0e6ed;
                padding: 10px 12px;
                border-radius: 8px;
                min-height: 20px;
            }
            QComboBox:hover {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
        """)
        self.department_combo.setFont(QFont("Poppins", 11))
        self.department_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        try:
            style_combobox(self.department_combo)
        except Exception:
            pass
        scroll_layout.addWidget(self.department_label)
        scroll_layout.addWidget(self.department_combo)

        self.program_label = create_label("Program:")
        self.program_combo = QComboBox()
        self.program_combo.setStyleSheet("""
            QComboBox {
                color: #2c3e50;
                background-color: white;
                border: 2px solid #e0e6ed;
                padding: 10px 12px;
                border-radius: 8px;
                min-height: 20px;
            }
            QComboBox:hover {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
        """)
        self.program_combo.setFont(QFont("Poppins", 11))
        self.program_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        try:
            style_combobox(self.program_combo)
        except Exception:
            pass
        scroll_layout.addWidget(self.program_label)
        scroll_layout.addWidget(self.program_combo)

        self.year_label = create_label("Year Level:")
        self.year_combo = QComboBox()
        self.year_combo.addItems(["1", "2", "3", "4"])
        self.year_combo.setStyleSheet("""
            QComboBox {
                color: #2c3e50;
                background-color: white;
                border: 2px solid #e0e6ed;
                padding: 10px 12px;
                border-radius: 8px;
                min-height: 20px;
            }
            QComboBox:hover {
                border: 2px solid #0d6efd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
        """)
        self.year_combo.setFont(QFont("Poppins", 11))
        self.year_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        try:
            style_combobox(self.year_combo)
        except Exception:
            pass
        scroll_layout.addWidget(self.year_label)
        scroll_layout.addWidget(self.year_combo)

        self.password_label = create_label("Password:")
        self.password_input = create_input()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._add_password_toggle(self.password_input)
        scroll_layout.addWidget(self.password_label)
        scroll_layout.addWidget(self.password_input)

        self.confirm_label = create_label("Confirm Password:")
        self.confirm_input = create_input()
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self._add_password_toggle(self.confirm_input)
        scroll_layout.addWidget(self.confirm_label)
        scroll_layout.addWidget(self.confirm_input)

        # ----------------------------
        # Register button
        # ----------------------------
        self.register_btn = QPushButton("Register")
        self.register_btn.setFont(QFont("Poppins", 14, QFont.Weight.Bold))  # Bigger text
        self.register_btn.setMinimumHeight(55)
        self.register_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.register_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0056b3, stop:1 #0d6efd);
                color: white;
                padding: 12px;
                border-radius: 12px;
                border: none;
                font-weight: 600;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #004494, stop:1 #0b5ed7);
                border: none;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #003875, stop:1 #0952bc);
                border: none;
            }
            QPushButton:focus {
                outline: none;
                border: none;
            }
        """)
        scroll_layout.addSpacing(20)
        scroll_layout.addWidget(self.register_btn)

        # ----------------------------
        # Back to Login button
        # ----------------------------
        self.back_to_login_btn = QPushButton("Back to Login")
        self.back_to_login_btn.setFont(QFont("Poppins", 12))
        self.back_to_login_btn.setMinimumHeight(45)
        self.back_to_login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_to_login_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #0056b3;
                padding: 10px;
                border-radius: 10px;
                border: 2px solid #0056b3;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #f0f8ff;
                border: 2px solid #0d6efd;
                color: #0d6efd;
            }
            QPushButton:pressed {
                background-color: #e0f0ff;
            }
        """)
        scroll_layout.addSpacing(10)
        scroll_layout.addWidget(self.back_to_login_btn)

        scroll_layout.addStretch()
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)

    def _update_year_controls(self, role_text: str):
        is_student = (role_text or "").strip().lower() == "student"
        # Show year level and program only for Students; hide for Faculty
        self.year_label.setVisible(is_student)
        self.year_combo.setVisible(is_student)
        self.program_label.setVisible(is_student)
        self.program_combo.setVisible(is_student)
        if not is_student:
            # Clear any previous selections to avoid confusion
            try:
                self.year_combo.setCurrentIndex(-1)
            except Exception:
                pass
            try:
                self.program_combo.setCurrentIndex(-1)
            except Exception:
                pass

    def _add_password_toggle(self, line_edit: QLineEdit):
        def _icon_eye(show: bool) -> QIcon:
            size = 24
            pm = QPixmap(size, size)
            pm.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pm)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            from PyQt6.QtGui import QColor, QPen

            pen = QPen(QColor(108, 117, 125))
            pen.setWidth(2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            # outer eye ellipse
            painter.drawEllipse(2, 6, 20, 12)

            if show:
                # draw filled pupil
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(44, 62, 80))
                painter.drawEllipse(8, 9, 8, 6)
            else:
                # draw a slash for hidden state
                pen2 = QPen(QColor(108, 117, 125))
                pen2.setWidth(2)
                painter.setPen(pen2)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawLine(4, 20, 20, 4)

            painter.end()
            return QIcon(pm)

        action = QAction(_icon_eye(False), "Show", line_edit)
        action.setCheckable(True)

        def on_toggled(checked: bool):
            if checked:
                line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
                action.setIcon(_icon_eye(True))
                action.setToolTip("Hide password")
            else:
                line_edit.setEchoMode(QLineEdit.EchoMode.Password)
                action.setIcon(_icon_eye(False))
                action.setToolTip("Show password")

        action.toggled.connect(on_toggled)
        line_edit.addAction(action, QLineEdit.ActionPosition.TrailingPosition)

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
