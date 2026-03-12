#admin_PopUps_view.py

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QSpinBox, QWidget, QFormLayout
)
from PyQt6.QtGui import QFont, QPalette, QColor, QPixmap, QPainter, QAction, QIcon
from PyQt6.QtCore import Qt


def styled_line_edit(placeholder: str = "") -> QLineEdit:
    """Creates a styled QLineEdit with consistent appearance"""
    le = QLineEdit()
    le.setPlaceholderText(placeholder)
    le.setFont(QFont("Poppins", 10))
    le.setFixedHeight(35)
    le.setStyleSheet("""
        QLineEdit {
            border: 1px solid #d0d0d0;
            border-radius: 6px;
            padding-left: 10px;
            background-color: white;
        }
        QLineEdit:focus {
            border: 2px solid #0056b3;
        }
    """)
    return le


def _add_password_toggle(line_edit: QLineEdit):
    """Attach a trailing eye icon action to toggle password visibility."""
    def _icon_eye(show: bool) -> QIcon:
        size = 20
        pm = QPixmap(size, size)
        pm.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        from PyQt6.QtGui import QColor, QPen

        pen = QPen(QColor(108, 117, 125))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(2, 5, 16, 10)

        if show:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(44, 62, 80))
            painter.drawEllipse(7, 7, 6, 6)
        else:
            pen2 = QPen(QColor(108, 117, 125))
            pen2.setWidth(2)
            painter.setPen(pen2)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(3, 18, 17, 4)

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
    try:
        line_edit.addAction(action, QLineEdit.ActionPosition.TrailingPosition)
    except Exception:
        pass

def populate_programs_into_combo(combo: QComboBox, programs_list):
    try:
        combo.clear()
        combo.addItem("", None)
        for p in (programs_list or []):
            pid = p.get('id') or p.get('prog_id')
            pname = p.get('name') or p.get('program_name') or str(pid)
            combo.addItem(pname, pid)
    except Exception:
        try:
            combo.clear()
            combo.addItem("", None)
        except Exception:
            pass

def apply_combo_popup_styles(combo: QComboBox):
    try:
        base = combo.styleSheet() or ""
        ss = base + "\nQComboBox QAbstractItemView { background-color: white; color: #111; selection-background-color: #e6f0ff; selection-color: #003366; } QComboBox QAbstractItemView::item:selected { background-color: #e6f0ff; color: #003366; } QComboBox QAbstractItemView::item:hover { background-color: #dbeeff; color: #003366; }"
        combo.setStyleSheet(ss)
        try:
            view = combo.view()
            view.setStyleSheet("QListView { background-color: white; color: #111; } QListView::item:selected { background-color: #e6f0ff; color: #003366; } QListView::item:hover { background-color: #dbeeff; color: #003366; }")
            try:
                pal = view.palette()
                pal.setColor(QPalette.ColorRole.Highlight, QColor('#e6f0ff'))
                pal.setColor(QPalette.ColorRole.HighlightedText, QColor('#003366'))
                view.setPalette(pal)
            except Exception:
                pass
        except Exception:
            pass
    except Exception:
        pass

class AddUserPopup(QDialog):
    def __init__(self, role: str):
        """
        Create popup to add new user
        role: 'admin', 'librarian', or 'student' (case-insensitive)
        """
        super().__init__()
        self.role = role.lower()

        if self.role == "admin":
            window_title = "Add Admin"
        elif self.role == "librarian":
            window_title = "Add Librarian"
        else:
            window_title = "Add Student/Faculty"

        self.setWindowTitle(window_title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.setModal(True)

        if self.role == "student":
            self.setFixedSize(450, 560)
        else:
            self.setFixedSize(450, 400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)
        self.setStyleSheet("background-color: white;")

        title = QLabel(window_title)
        title.setFont(QFont("Poppins", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #0056b3;")
        main_layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(12)

        label_style = "font-family: Poppins; font-size: 10pt; color: #333;"

        name_label = QLabel("Name:")
        name_label.setStyleSheet(label_style)
        self.full_name_input = styled_line_edit("Enter name")
        form_layout.addRow(name_label, self.full_name_input)

        email_label = QLabel("Email:")
        email_label.setStyleSheet(label_style)
        self.email_input = styled_line_edit("email@example.com")
        form_layout.addRow(email_label, self.email_input)

        password_label = QLabel("Password:")
        password_label.setStyleSheet(label_style)
        self.password_input = styled_line_edit("Enter password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        try:
            _add_password_toggle(self.password_input)
        except Exception:
            pass
        form_layout.addRow(password_label, self.password_input)

        confirm_label = QLabel("Confirm Password:")
        confirm_label.setStyleSheet(label_style)
        self.confirm_password_input = styled_line_edit("Confirm password")
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        try:
            _add_password_toggle(self.confirm_password_input)
        except Exception:
            pass
        form_layout.addRow(confirm_label, self.confirm_password_input)

        if self.role == "student":

            role_label = QLabel("Role:")
            role_label.setStyleSheet(label_style)

            self.role_dropdown = QComboBox()
            self.role_dropdown.addItems(["Student", "Faculty"])
            self.role_dropdown.setFont(QFont("Poppins", 10))
            self.role_dropdown.setFixedHeight(35)
            self.role_dropdown.setStyleSheet("""
                QComboBox {
                    border: 1px solid #8c8c8c;
                    border-radius: 6px;
                    padding-left: 10px;
                    background-color: #fafafa;
                }
                QComboBox:hover { border: 1px solid #0056b3; }
                QComboBox::drop-down { width: 30px; border-left: 1px solid #bfbfbf; background-color: #e6e6e6; border-top-right-radius: 6px; border-bottom-right-radius: 6px; }
                QComboBox::down-arrow { image: url(:/qt-project.org/styles/commonstyle/images/arrow-down-16.png); width: 14px; height: 14px; }
                QComboBox QAbstractItemView::item:selected { background-color: #e6f0ff; color: #003366; }
                QComboBox QAbstractItemView::item:hover { background-color: #dbeeff; color: #003366; }
            """)
            apply_combo_popup_styles(self.role_dropdown)
            form_layout.addRow(role_label, self.role_dropdown)

            id_label = QLabel("Student/Faculty ID:")
            id_label.setStyleSheet(label_style)
            self.student_id_input = styled_line_edit("Enter ID")
            form_layout.addRow(id_label, self.student_id_input)

            dept_label = QLabel("Department:")
            dept_label.setStyleSheet(label_style)
            self.department_input = QComboBox()
            self.department_input.setFont(QFont("Poppins", 10))
            self.department_input.setFixedHeight(35)
            self.department_input.setStyleSheet("""
                QComboBox { border: 1px solid #8c8c8c; border-radius: 6px; padding-left: 10px; background-color: #fafafa; }
                QComboBox:hover { border: 1px solid #0056b3; }
                QComboBox QAbstractItemView::item:selected { background-color: #e6f0ff; color: #003366; }
                QComboBox QAbstractItemView::item:hover { background-color: #dbeeff; color: #003366; }
            """)
            apply_combo_popup_styles(self.department_input)

            self.department_input.addItem("", None)

            form_layout.addRow(dept_label, self.department_input)

            course_label = QLabel("Course:")
            course_label.setStyleSheet(label_style)
            self.course_label = course_label
            self.course_input = QComboBox()
            self.course_input.setFont(QFont("Poppins", 10))
            self.course_input.setFixedHeight(35)
            self.course_input.setStyleSheet("""
                QComboBox { border: 1px solid #8c8c8c; border-radius: 6px; padding-left: 10px; background-color: #fafafa; }
                QComboBox:hover { border: 1px solid #0056b3; }
                QComboBox QAbstractItemView::item:selected { background-color: #e6f0ff; color: #003366; }
                QComboBox QAbstractItemView::item:hover { background-color: #dbeeff; color: #003366; }
            """)
            apply_combo_popup_styles(self.course_input)
            self.course_input.addItem("", None)
            form_layout.addRow(course_label, self.course_input)

            year_label = QLabel("Year Level:")
            year_label.setStyleSheet(label_style)
            self.year_label = year_label
            self.year_level_input = QSpinBox()
            self.year_level_input.setRange(1, 12)
            self.year_level_input.setValue(1)
            self.year_level_input.setFixedHeight(35)
            self.year_level_input.setFont(QFont("Poppins", 10))
            form_layout.addRow(year_label, self.year_level_input)

            self.role_dropdown.currentTextChanged.connect(self.on_role_changed)

        else:
            role_label = QLabel("Role:")
            role_label.setStyleSheet(label_style)
            self.role_input = styled_line_edit(self.role.capitalize())
            self.role_input.setReadOnly(True)
            self.role_input.setStyleSheet("""
                QLineEdit {
                    background-color: #f5f5f5;
                    border: 1px solid #d0d0d0;
                    border-radius: 6px;
                    padding-left: 10px;
                    color: #666;
                }
            """)
            form_layout.addRow(role_label, self.role_input)

        main_layout.addLayout(form_layout)
        main_layout.addStretch()

        try:
            self._department_changed_callback = None
        except Exception:
            self._department_changed_callback = None

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.save_btn = QPushButton("SAVE")
        self.save_btn.setFixedSize(100, 40)
        self.save_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self.save_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:1 #15803d); color: white; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #13863e, stop:1 #116c33); }
        """)

        self.cancel_btn = QPushButton("CANCEL")
        self.cancel_btn.setFixedSize(100, 40)
        self.cancel_btn.setFont(QFont("Poppins", 11))
        self.cancel_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991217); }
        """)

        btn_row.addWidget(self.save_btn)
        btn_row.addSpacing(10)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        self.cancel_btn.clicked.connect(self.reject)

    def populate_departments(self, departments):
        try:
            self.department_input.clear()
            self.department_input.addItem("", None)
            for d in (departments or []):
                did = d.get('id') or d.get('dept_id')
                dname = d.get('name') or d.get('department_name') or str(did)
                self.department_input.addItem(dname, did)
            if hasattr(self, '_initial_dept_id') and self._initial_dept_id is not None:
                try:
                    idx = next((i for i in range(self.department_input.count()) if self.department_input.itemData(i) == self._initial_dept_id), 0)
                    self.department_input.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            try:
                self.department_input.clear()
                self.department_input.addItem("", None)
            except Exception:
                pass

    def populate_programs(self, programs):
        try:
            populate_programs_into_combo(self.course_input, programs)
            # if an initial program id was provided, select it
            if hasattr(self, '_initial_prog_id') and self._initial_prog_id is not None:
                try:
                    idx = next((i for i in range(self.course_input.count()) if self.course_input.itemData(i) == self._initial_prog_id), 0)
                    self.course_input.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            try:
                self.course_input.clear()
                self.course_input.addItem("", None)
            except Exception:
                pass

    def set_department_changed_callback(self, callback):
        """Controller can provide a callback that accepts the selected dept_id."""
        try:
            try:
                self.department_input.currentIndexChanged.disconnect()
            except Exception:
                pass
            self.department_input.currentIndexChanged.connect(lambda i: callback(self.department_input.itemData(i)))
        except Exception:
            pass

    def set_selected_department(self, dept_id):
        try:
            if dept_id is None:
                return
            idx = next((i for i in range(self.department_input.count()) if self.department_input.itemData(i) == dept_id), None)
            if idx is not None:
                self.department_input.setCurrentIndex(idx)
        except Exception:
            pass

    def set_selected_program(self, prog_id):
        try:
            if prog_id is None:
                return
            idx = next((i for i in range(self.course_input.count()) if self.course_input.itemData(i) == prog_id), None)
            if idx is not None:
                self.course_input.setCurrentIndex(idx)
        except Exception:
            pass

    def on_role_changed(self, role_text):
        """Enable/disable Course and Year Level based on role selection"""
        is_student = (role_text == "Student")

        self.course_input.setEnabled(is_student)
        self.year_level_input.setEnabled(is_student)
        self.course_label.setEnabled(is_student)
        self.year_label.setEnabled(is_student)

    def get_input_data(self):
        """Returns all input data from the form"""
        if self.role == "student":
            selected_role = self.role_dropdown.currentText()

            if selected_role == "Student":
                return {
                    "name": self.full_name_input.text(),
                    "email": self.email_input.text(),
                    "password": self.password_input.text(),
                    "confirm_password": self.confirm_password_input.text(),
                    "role": selected_role,
                    "student_id": self.student_id_input.text(),
                    "department": self.department_input.currentData(),
                    "course": self.course_input.currentData(),
                    "year_level": self.year_level_input.value()
                }
            else: 
                return {
                    "name": self.full_name_input.text(),
                    "email": self.email_input.text(),
                    "password": self.password_input.text(),
                    "confirm_password": self.confirm_password_input.text(),
                    "role": selected_role,
                    "student_id": self.student_id_input.text(),
                    "department": self.department_input.currentData(),
                    "course": None,
                    "year_level": None
                }

        else: 
            return {
                "name": self.full_name_input.text(),
                "email": self.email_input.text(),
                "password": self.password_input.text(),
                "confirm_password": self.confirm_password_input.text(),
                "role": self.role.capitalize()
            }

class EditUserPopup(QDialog):
    def __init__(self, user_data: dict):
        """
        Create popup to edit existing user
        user_data: dict with keys: id, name, email, role, and optional student-specific fields
        """
        super().__init__()
        self.user_data = user_data
        self.role = (user_data.get('role', '')).lower()

        if self.role == "admin":
            window_title = "Edit Admin"
        elif self.role == "librarian":
            window_title = "Edit Librarian"
        elif self.role == "student":
            window_title = "Edit Student"
        elif self.role == "faculty":
            window_title = "Edit Faculty"
        else:
            window_title = "Edit User"

        self.setWindowTitle(window_title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.setModal(True)

        if self.role in ("student", "faculty"):
            self.setFixedSize(450, 480)
        else:
            self.setFixedSize(450, 320)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)
        self.setStyleSheet("background-color: white;")

        title = QLabel(window_title)
        title.setFont(QFont("Poppins", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #0056b3;")
        main_layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setHorizontalSpacing(15)
        form_layout.setVerticalSpacing(12)

        label_style = "font-family: Poppins; font-size: 10pt; color: #333;"

        name_label = QLabel("Name:")
        name_label.setStyleSheet(label_style)
        self.full_name_input = styled_line_edit("Enter name")
        self.full_name_input.setText(user_data.get('name', ''))
        form_layout.addRow(name_label, self.full_name_input)

        email_label = QLabel("Email:")
        email_label.setStyleSheet(label_style)
        self.email_input = styled_line_edit("email@example.com")
        self.email_input.setText(user_data.get('email', ''))
        form_layout.addRow(email_label, self.email_input)

        role_label = QLabel("Role:")
        role_label.setStyleSheet(label_style)
        self.role_input = styled_line_edit()
        self.role_input.setText(user_data.get('role', '').capitalize())
        self.role_input.setReadOnly(True)
        self.role_input.setStyleSheet("""
            QLineEdit {
                background-color: #f5f5f5;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                padding-left: 10px;
                color: #666;
            }
        """)
        form_layout.addRow(role_label, self.role_input)

        if self.role in ("student", "faculty"):

            id_label = QLabel("Student/Faculty ID:")
            id_label.setStyleSheet(label_style)
            self.student_id_input = styled_line_edit("Enter ID")
            self.student_id_input.setText(user_data.get('student_faculty_id', user_data.get('student_id', '')))
            form_layout.addRow(id_label, self.student_id_input)

            dept_label = QLabel("Department:")
            dept_label.setStyleSheet(label_style)
            self.department_input = QComboBox()
            self.department_input.setFont(QFont("Poppins", 10))
            self.department_input.setFixedHeight(35)
            self.department_input.setStyleSheet("""
                QComboBox { border: 1px solid #8c8c8c; border-radius: 6px; padding-left: 10px; background-color: #fafafa; }
                QComboBox:hover { border: 1px solid #0056b3; }
            """)
            apply_combo_popup_styles(self.department_input)
            try:
                self.department_input.view().setStyleSheet("QListView::item:selected { background-color: #e6f0ff; color: #003366; } QListView::item:hover { background-color: #dbeeff; color: #003366; }")
            except Exception:
                pass

            self.department_input.addItem("", None)

            self._initial_dept_id = user_data.get('dept_id') or user_data.get('department')
            form_layout.addRow(dept_label, self.department_input)

            course_label = QLabel("Course:")
            course_label.setStyleSheet(label_style)
            if self.role == "student":
                self.course_input = QComboBox()
                self.course_input.setFont(QFont("Poppins", 10))
                self.course_input.setFixedHeight(35)
                self.course_input.setStyleSheet("""
                    QComboBox { border: 1px solid #8c8c8c; border-radius: 6px; padding-left: 10px; background-color: #fafafa; }
                    QComboBox:hover { border: 1px solid #0056b3; }
                """)
                apply_combo_popup_styles(self.course_input)
                try:
                    self.course_input.view().setStyleSheet("QListView::item:selected { background-color: #e6f0ff; color: #003366; } QListView::item:hover { background-color: #dbeeff; color: #003366; }")
                except Exception:
                    pass
                self.course_input.addItem("", None)
                self._initial_prog_id = user_data.get('prog_id') or user_data.get('course')

                try:
                    self._department_changed_callback = None
                except Exception:
                    self._department_changed_callback = None
                form_layout.addRow(course_label, self.course_input)

                year_label = QLabel("Year Level:")
                year_label.setStyleSheet(label_style)
                self.year_level_input = QSpinBox()
                self.year_level_input.setRange(1, 12)
                self.year_level_input.setValue(user_data.get('year_level', 1))
                self.year_level_input.setFixedHeight(35)
                self.year_level_input.setFont(QFont("Poppins", 10))
                form_layout.addRow(year_label, self.year_level_input)
            else:
                pass

        main_layout.addLayout(form_layout)
        main_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.save_btn = QPushButton("UPDATE")
        self.save_btn.setFixedSize(100, 40)
        self.save_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self.save_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3b82f6, stop:1 #2563eb); color: white; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563eb, stop:1 #184fcf); }
        """)

        self.cancel_btn = QPushButton("CANCEL")
        self.cancel_btn.setFixedSize(100, 40)
        self.cancel_btn.setFont(QFont("Poppins", 11))
        self.cancel_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991217); }
        """)

        btn_row.addWidget(self.save_btn)
        btn_row.addSpacing(10)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        self.cancel_btn.clicked.connect(self.reject)

    def get_input_data(self):
        """Returns all input data from the form"""
        base_data = {
            "id": self.user_data.get('id'),
            "name": self.full_name_input.text(),
            "email": self.email_input.text(),
            "role": self.role
        }

        if self.role in ("student", "faculty"):
            base_data["student_id"] = self.student_id_input.text()
            try:
                base_data["department"] = self.department_input.currentData()
            except Exception:
                base_data["department"] = self.department_input.text() if hasattr(self.department_input, 'text') else None

            if self.role == "student":
                try:
                    base_data["course"] = self.course_input.currentData()
                except Exception:
                    base_data["course"] = self.course_input.text() if hasattr(self.course_input, 'text') else None
                base_data["year_level"] = self.year_level_input.value()
            else:  # Faculty
                base_data["course"] = None
                base_data["year_level"] = None

        return base_data

    def populate_departments(self, departments):
        """Populate department combo from a list of dicts (controller supplies DB rows)."""
        try:
            if not hasattr(self, 'department_input'):
                return
            self.department_input.clear()
            self.department_input.addItem("", None)
            for d in (departments or []):
                did = d.get('id') or d.get('dept_id')
                dname = d.get('name') or d.get('department_name') or str(did)
                self.department_input.addItem(dname, did)
            if hasattr(self, '_initial_dept_id') and self._initial_dept_id is not None:
                try:
                    idx = next((i for i in range(self.department_input.count()) if self.department_input.itemData(i) == self._initial_dept_id), 0)
                    self.department_input.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            try:
                self.department_input.clear()
                self.department_input.addItem("", None)
            except Exception:
                pass

    def populate_programs(self, programs):
        """Populate course/program combo from provided list (controller supplies DB rows)."""
        try:
            if not hasattr(self, 'course_input'):
                return
            populate_programs_into_combo(self.course_input, programs)
            if hasattr(self, '_initial_prog_id') and self._initial_prog_id is not None:
                try:
                    idx = next((i for i in range(self.course_input.count()) if self.course_input.itemData(i) == self._initial_prog_id), 0)
                    self.course_input.setCurrentIndex(idx)
                except Exception:
                    pass
        except Exception:
            try:
                self.course_input.clear()
                self.course_input.addItem("", None)
            except Exception:
                pass

    def set_department_changed_callback(self, callback):
        """Allow controller to attach a callback when department selection changes."""
        try:
            if not hasattr(self, 'department_input'):
                return
            try:
                self.department_input.currentIndexChanged.disconnect()
            except Exception:
                pass
            self.department_input.currentIndexChanged.connect(lambda i: callback(self.department_input.itemData(i)))
        except Exception:
            pass

    def set_selected_department(self, dept_id):
        try:
            if not hasattr(self, 'department_input') or dept_id is None:
                return
            idx = next((i for i in range(self.department_input.count()) if self.department_input.itemData(i) == dept_id), None)
            if idx is not None:
                self.department_input.setCurrentIndex(idx)
        except Exception:
            pass

    def set_selected_program(self, prog_id):
        try:
            if not hasattr(self, 'course_input') or prog_id is None:
                return
            idx = next((i for i in range(self.course_input.count()) if self.course_input.itemData(i) == prog_id), None)
            if idx is not None:
                self.course_input.setCurrentIndex(idx)
        except Exception:
            pass

class ConfirmDeletePopup(QDialog):
    def __init__(self):
        """
        Create confirmation popup for deleting user
        """
        super().__init__()

        self.setWindowTitle("Confirm Delete")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.setModal(True)
        self.setFixedSize(400, 200)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)
        self.setStyleSheet("background-color: white;")

        title = QLabel("⚠️ Confirm Delete")
        title.setFont(QFont("Poppins", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #dc2626;")
        main_layout.addWidget(title)

        message = QLabel("Are you sure you want to delete this user?\nThis action cannot be undone.")
        message.setFont(QFont("Poppins", 10))
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setStyleSheet("color: #374151; line-height: 1.5;")
        message.setWordWrap(True)
        main_layout.addWidget(message)

        main_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.delete_btn = QPushButton("DELETE")
        self.delete_btn.setFixedSize(100, 40)
        self.delete_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self.delete_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991217); }
        """)

        self.cancel_btn = QPushButton("CANCEL")
        self.cancel_btn.setFixedSize(100, 40)
        self.cancel_btn.setFont(QFont("Poppins", 11))
        self.cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 6px; padding: 8px 12px; font-weight: 600; }
            QPushButton:hover { background-color: #d1d5db; }
        """)

        btn_row.addWidget(self.delete_btn)
        btn_row.addSpacing(10)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        self.delete_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)


class ConfirmLogoutPopup(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirm Logout")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        self.setModal(True)
        self.setFixedSize(420, 200)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(12)
        self.setStyleSheet("background-color: white;")

        title = QLabel("Confirm Logout")
        title.setFont(QFont("Poppins", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #1f2937;")
        main_layout.addWidget(title)

        msg = QLabel("Are you sure you want to log out?")
        msg.setFont(QFont("Poppins", 10))
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg.setWordWrap(True)
        msg.setStyleSheet("color: #374151;")
        main_layout.addWidget(msg)

        main_layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.logout_btn = QPushButton("LOGOUT")
        self.logout_btn.setFixedSize(110, 40)
        self.logout_btn.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self.logout_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; }
            QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #b91c1c, stop:1 #991217); }
        """)

        self.cancel_btn = QPushButton("CANCEL")
        self.cancel_btn.setFixedSize(110, 40)
        self.cancel_btn.setFont(QFont("Poppins", 11))
        self.cancel_btn.setStyleSheet("""
            QPushButton { background-color: #e5e7eb; color: #111827; border: none; border-radius: 6px; }
            QPushButton:hover { background-color: #d1d5db; }
        """)

        btn_row.addWidget(self.cancel_btn)
        btn_row.addSpacing(12)
        btn_row.addWidget(self.logout_btn)
        btn_row.addStretch()

        main_layout.addLayout(btn_row)

        self.logout_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
