#login_controller.py

import re
from models.user_model import UserModel
from views.login_view import LoginWindow
from controllers.registration_controller import RegistrationController
from controllers.admin_dashboard_controller import AdminDashboardController
from controllers.librarian_dashboard_controller import LibrarianDashboardController
from controllers.student_faculty_repository_controller import StudentFacultyRepositoryController
from views.student_faculty_repository_view import StudentFacultyRepositoryView
from utils.security import verify_password

class LoginController:
    def __init__(self):
        self.model = UserModel()
        self.view = LoginWindow()

        self.view.register_btn.clicked.connect(self.open_registration_controller)
        self.view.login_btn.clicked.connect(self.handle_login)
        try:
            self.view.text_password.returnPressed.connect(self.handle_login)
        except Exception:
            pass

    def show(self):
        try:
            try:
                if hasattr(self.view, 'show_preferred'):
                    self.view.show_preferred()
                    return
            except Exception:
                pass
            try:
                self.view.show()
            except Exception:
                pass
        except Exception:
            try:
                self.view.show()
            except Exception:
                pass

    def hide(self):
        self.view.hide()

    def _sanitize_email(self, email: str) -> str:
        return (email or "").strip().lower()

    def _valid_email(self, email: str) -> bool:
        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        return bool(re.match(pattern, email))

    def handle_login(self):
        email = self._sanitize_email(self.view.text_email.text())

        import unicodedata
        raw_pwd = self.view.text_password.text() or ""
        password = unicodedata.normalize("NFC", raw_pwd).strip()

        password = password.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "")

        if not email or not self._valid_email(email):
            try:
                self.view.show_warning("Invalid Email", "Please enter a valid email address.")
            except Exception:
                pass
            return

        if not password:
            try:
                self.view.show_warning("Missing Password", "Please enter your password.")
            except Exception:
                pass
            return

        try:
            user = self.model.get_user_by_email(email)

            if not user:
                try:
                    self.view.show_warning("Login Failed", "Invalid email or password.")
                except Exception:
                    pass
                self.view.text_password.clear()
                return

            stored = user.get('password', '') or ''
            stored = stored.strip()
            valid = verify_password(password, stored)
            if not valid:
                valid = (password == stored)

            if not valid:
                try:
                    self.view.show_warning("Login Failed", "Invalid email or password.")
                except Exception:
                    pass
                self.view.text_password.clear()
                return

            user = self._normalize_user_keys(user)

            role = (user.get('role') or '').strip()

            if role.lower() == 'admin':
                self._open_admin_dashboard(user)
            elif role.lower() in ('librarian',):
                self._open_librarian_dashboard(user)
            elif role.lower() in ('student', 'faculty'):

                try:
                    repo_view = StudentFacultyRepositoryView(user_data=user)
                    self.student_repo_controller = StudentFacultyRepositoryController(repo_view)

                    try:
                        if hasattr(repo_view, 'show_preferred'):
                            repo_view.show_preferred()
                        else:
                            try:
                                repo_view.showMaximized()
                            except Exception:
                                repo_view.show()
                    except Exception:
                        try:
                            repo_view.show()
                        except Exception:
                            pass
                    self.hide()
                except Exception as e:
                    try:
                        self.view.show_error("Unable to open Repository",
                                             f"Login succeeded, but failed to open the Student/Faculty Repository.\n\nDetails: {e}")
                    except Exception:
                        pass
            else:
                try:
                    self.view.show_info("Login Successful", f"Welcome, {user.get('name', 'User')}!")
                except Exception:
                    pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"An error occurred during login: {str(e)}")
            except Exception:
                pass

    def _open_admin_dashboard(self, user: dict):
        try:
            safe_user = self._normalize_user_keys(user)
            try:
                safe_user = dict(safe_user) if isinstance(safe_user, dict) else {}
            except Exception:
                safe_user = {}

            import traceback as _tb
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\n=== Admin Dashboard Init Start ===\n')
                    _f.write(f'User passed: {safe_user.get("email","<no-email>")}\n')
            except Exception:
                pass

            try:
                try:
                    self.admin_controller = AdminDashboardController(safe_user)
                except Exception:
                    self.admin_controller = None
            except Exception as e:
                tb = _tb.format_exc()
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\n=== Admin Dashboard Init Error ===\n')
                        _f.write(tb)
                except Exception:
                    pass
                try:
                    self.view.show_error("Unable to open Admin Dashboard",
                                         f"Login succeeded, but failed to initialize the Admin Dashboard.\n\nDetails: {e}\n\nSee error_log.txt for full traceback.")
                except Exception:
                    pass
                self.admin_controller = None

            try:
                if getattr(self, 'admin_controller', None):
                    try:
                        v = getattr(self.admin_controller, 'dashboard_view', None)
                        if v is not None:
                            try:
                                if hasattr(v, 'show_preferred'):
                                    v.show_preferred()
                                else:
                                    try:
                                        v.showMaximized()
                                    except Exception:
                                        v.show()
                            except Exception:
                                try:
                                    v.show()
                                except Exception:
                                    pass
                        else:
                            raise RuntimeError('Controller has no dashboard_view')
                    except Exception as e:
                        tb = _tb.format_exc()
                        try:
                            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                _f.write('\n=== Admin Dashboard Controller Show Error (fallback to view) ===\n')
                                _f.write(tb)
                        except Exception:
                            pass
                        self.admin_controller = None

                if not getattr(self, 'admin_controller', None):
                    try:
                        from views.admin_dashboard_view import AdminDashboardView
                        self.admin_view = AdminDashboardView(safe_user)
                        try:
                            self.admin_view.showMaximized()
                        except Exception:
                            self.admin_view.show()
                        try:
                            self.admin_view.raise_()
                            self.admin_view.activateWindow()
                        except Exception:
                            pass
                        try:
                            pass
                        except Exception:
                            pass
                    except Exception as e:
                        tb = _tb.format_exc()
                        try:
                            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                _f.write('\n=== Admin Dashboard Direct View Error ===\n')
                                _f.write(tb)
                        except Exception:
                            pass
                        try:
                            self.view.show_error("Unable to open Admin Dashboard",
                                                 f"Login succeeded, but failed to open the Admin Dashboard view.\n\nDetails: {e}\n\nSee error_log.txt for full traceback.")
                        except Exception:
                            pass
                        return

            finally:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\n=== Admin Dashboard Init End ===\n')
                except Exception:
                    pass

            try:
                try:
                    self.view.close()
                except Exception:
                    try:
                        self.view.hide()
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception as e:
            import traceback as _tb
            tb = _tb.format_exc()
            try:
                with open("error_log.txt", "a", encoding="utf-8") as _f:
                    _f.write("\n=== Admin Dashboard Open Error ===\n")
                    _f.write(tb)
            except Exception:
                pass
            try:
                self.view.show_error("Unable to open Admin Dashboard",
                                     f"Login succeeded, but failed to open the Admin Dashboard.\n\nDetails: {e}\n\nSee error_log.txt for full traceback.")
            except Exception:
                pass

    def _open_librarian_dashboard(self, user: dict):
        try:
            self.librarian_controller = LibrarianDashboardController(user)
            self.librarian_controller.show()
            self.hide()
        except Exception as e:
            try:
                self.view.show_error("Unable to open Librarian Dashboard",
                                     f"Login succeeded, but failed to open the Librarian Dashboard.\n\nDetails: {e}")
            except Exception:
                pass

    def open_registration_controller(self):
        """Open registration window"""
        self.registration_controller = RegistrationController(login_controller=self)
        self.registration_controller.show()
        self.hide()

    def _normalize_user_keys(self, user: dict) -> dict:
        if not isinstance(user, dict):
            return user or {}
        u = dict(user)

        if 'full_name' in u and 'name' not in u:
            try:
                u['name'] = u.pop('full_name')
            except Exception:
                u['name'] = u.get('full_name')
        if 'user_full_name' in u and 'name' not in u:
            u['name'] = u.get('user_full_name')
        if 'user_name' in u and 'name' not in u:
            u['name'] = u.get('user_name')
        if 'email' not in u:
            for alt in ('user_email', 'email_address'):
                if alt in u:
                    u['email'] = u.get(alt)
                    break
        u.setdefault('name', '')
        u.setdefault('email', '')
        return u



