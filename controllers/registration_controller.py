#registration_controller.py

import re
from views.registration_view import RegistrationView
from models.user_model import UserModel
from models.department_model import DepartmentModelDB
from models.program_model import ProgramModelDB
from controllers import login_controller
from utils.security import hash_password
from database.connection import get_connection
from controllers.admin_transaction_logger import log_transaction

class RegistrationController:
    def __init__(self, login_controller=None):
        self.model = UserModel()
        self.department_model = DepartmentModelDB()
        self.program_model = ProgramModelDB()
        self.view = RegistrationView()
        self.login_controller = login_controller
        self.view.back_to_login_btn.clicked.connect(self.go_back_to_login)
        self.view.register_btn.clicked.connect(self.handle_register)
        self.load_departments()
        self.load_programs()
        try:
            self.view.department_combo.currentIndexChanged.connect(self.on_department_changed)
        except Exception:
            pass

    def load_departments(self):
        """Load departments from database and populate the dropdown"""
        try:
            departments = self.department_model.getAllDepartments()
            self.view.department_combo.clear()
            self.view.department_combo.addItem("-- Select Department --", None)
            for dept in departments:
                self.view.department_combo.addItem(dept['name'], dept['id'])
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to load departments: {str(e)}")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\nRegistrationController.load_departments error: {e}\n")
                except Exception:
                    pass

    def show(self):
        self.view.show()

    def load_programs(self, dept_id: int | None = None):
        """Load programs filtered by department (if provided) and populate the dropdown"""
        try:
            self.view.program_combo.clear()
            self.view.program_combo.addItem("-- Select Program --", None)
            programs = []
            if dept_id is not None:
                try:
                    programs = self.program_model.getProgramsByDepartment(dept_id) or []
                except Exception:
                    programs = []

            if not programs:
                try:
                    programs = self.program_model.getAllPrograms() or []
                except Exception:
                    programs = []

            for prog in programs:
                try:
                    self.view.program_combo.addItem(prog.get('name') or prog.get('program_name') or str(prog.get('id')), prog.get('id'))
                except Exception:
                    try:
                        self.view.program_combo.addItem(str(prog), prog)
                    except Exception:
                        pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to load programs: {str(e)}")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\nRegistrationController.load_programs error: {e}\n")
                except Exception:
                    pass

    def on_department_changed(self, idx: int):
        dept_id = self.view.department_combo.currentData()
        if dept_id is None:
            self.load_programs(None)
        else:
            self.load_programs(dept_id)

    def hide(self):
        self.view.hide()

    def go_back_to_login(self):
        """Navigate back to the login page"""
        self.hide()
        if self.login_controller:
            self.login_controller.show()
        else:
            from controllers.login_controller import LoginController
            self.login_controller = LoginController()
            self.login_controller.show()

    def open_login_controller(self):
        """Open """
        login_controller.show()

    def _sanitize_name(self, name: str) -> str:
        name = (name or "").strip()
        name = re.sub(r"\s+", " ", name)
        return name

    def _sanitize_email(self, email: str) -> str:
        return (email or "").strip().lower()

    def _valid_email(self, email: str) -> bool:
        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        return bool(re.match(pattern, email))

    def _valid_name(self, name: str) -> bool:
        return bool(re.match(r"^[A-Za-z][A-Za-z '\-\.]{1,}$", name))

    def _valid_id(self, id_value: str) -> bool:
        return bool(re.match(r"^[A-Za-z0-9_\-]{3,}$", (id_value or "").strip()))

    def _valid_password(self, pwd: str) -> tuple[bool, str]:
        if not pwd or len(pwd) < 6:
            return False, "Password must be at least 6 characters long."
        return True, ""

    def handle_register(self):
        try:
            role_text = (self.view.role_combo.currentText() or "").strip()
            role = role_text.lower()
            full_name = self._sanitize_name(self.view.name_input.text())
            email = self._sanitize_email(self.view.email_input.text())
            student_faculty_id = (self.view.id_input.text() or "").strip()

            dept_id = self.view.department_combo.currentData()
            program_id = self.view.program_combo.currentData()

            year_level = self.view.year_combo.currentText()
            if role != "student":
                year_level = None

            password = self.view.password_input.text() or ""
            confirm = self.view.confirm_input.text() or ""

            if role not in ("student", "faculty"):
                try:
                    self.view.show_warning("Invalid Input", "Please select a valid role.")
                except Exception:
                    pass
                return

            if not full_name or not self._valid_name(full_name):
                try:
                    self.view.show_warning("Invalid Name", "Please enter a valid full name.")
                except Exception:
                    pass
                return

            if not email or not self._valid_email(email):
                try:
                    self.view.show_warning("Invalid Email", "Please enter a valid email address.")
                except Exception:
                    pass
                return

            if not student_faculty_id or not self._valid_id(student_faculty_id):
                try:
                    self.view.show_warning("Invalid ID", "Please enter a valid Student/Faculty ID (min 3 characters, letters/numbers only).")
                except Exception:
                    pass
                return

            if dept_id is None:
                try:
                    self.view.show_warning("Missing Department", "Please select a department.")
                except Exception:
                    pass
                return

            if role == "student" and program_id is None:
                try:
                    self.view.show_warning("Missing Program", "Please select a program.")
                except Exception:
                    pass
                return

            if role == "student" and not year_level:
                try:
                    self.view.show_warning("Missing Year Level", "Please select a year level.")
                except Exception:
                    pass
                return

            if password != confirm:
                try:
                    self.view.show_warning("Password Mismatch", "Password and confirmation do not match.")
                except Exception:
                    pass
                return

            ok, msg = self._valid_password(password)
            if not ok:
                try:
                    self.view.show_warning("Weak Password", msg)
                except Exception:
                    pass
                return

            existing = self.model.get_user_by_email(email)
            if existing:
                try:
                    self.view.show_info("Email In Use", "An account with this email already exists.")
                except Exception:
                    pass
                return

            hashed = hash_password(password)

            is_student = 1 if role == "student" else 0
            try:
                year_level_int = int(year_level) if (role == "student" and year_level) else None
            except Exception:
                year_level_int = None

            self.model.register_user(
                name=full_name,
                email=email,
                password=hashed,
                role=role,
                is_student=is_student,
                student_faculty_id=student_faculty_id,
                dept_id=dept_id,
                prog_id=program_id,
                year_level=year_level_int,
            )

            try:
                module = role.title() if role else 'User'
                target_label = email
                remarks = f"Self-Registered {module} Account"
                status = 'Success'
                try:
                    log_transaction('CREATE', module, None, target_label, remarks, status)
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('\nFailed to invoke transaction logger for self-registration: ' + str(target_label) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                if self.view.show_yes_no("Registration Successful", "Your account has been created. Go to login now?"):
                    self.go_back_to_login()
                else:
                    self.view.password_input.clear()
                    self.view.confirm_input.clear()
            except Exception:
                try:
                    self.view.password_input.clear()
                    self.view.confirm_input.clear()
                except Exception:
                    pass
            else:
                self.view.password_input.clear()
                self.view.confirm_input.clear()

        except Exception as e:
            try:
                self.view.show_error("Registration Error", f"An error occurred: {str(e)}")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\nRegistrationController.handle_register error: {e}\n")
                except Exception:
                    pass




