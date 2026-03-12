#controllers/admin_PopUps_controller.py   


from models.user_model import UserModel
from models.department_model import DepartmentModelDB
from models.program_model import ProgramModelDB
from database.connection import get_connection
from utils.security import hash_password
from utils.app_signals import app_signals
from controllers.admin_transaction_logger import log_transaction


class PopUpsController:
    def __init__(self, model: UserModel):
        """Initialize controller with database model"""
        self.model = model

    def add_user(self, data):
        if data.get('password') != data.get('confirm_password'):
            raise ValueError("Passwords do not match")

        role_lower = (data.get("role") or "").lower()
        is_student = 1 if role_lower in ("student", "faculty") else 0

        raw_password = data.get('password') or ''
        hashed_password = hash_password(raw_password) if raw_password else ''

        if role_lower == "student":
            self.model.register_user(
                name=data.get("name"),
                email=data.get("email"),
                password=hashed_password,
                role=role_lower,
                is_student=is_student,
                student_faculty_id=data.get("student_id"),
                dept_id=data.get("department"),
                prog_id=data.get("course"),
                year_level=data.get("year_level"),
            )
        elif role_lower == "faculty":
            self.model.register_user(
                name=data.get("name"),
                email=data.get("email"),
                password=hashed_password,
                role=role_lower,
                is_student=is_student,
                student_faculty_id=data.get("student_id"),
                dept_id=data.get("department"),
                prog_id=None,
                year_level=None,
            )
        else:
            self.model.register_user(
                name=data.get("name"),
                email=data.get("email"),
                password=hashed_password,
                role=role_lower,
                is_student=is_student,
                student_faculty_id=None,
                dept_id=None,
                prog_id=None,
                year_level=None,
            )

        try:
            app_signals.user_list_changed.emit()
        except Exception:
            pass

        try:
            try:
                performer_id = data.get('_performed_by') if isinstance(data, dict) else None
                role_title = (data.get('role') or '').strip().title() if isinstance(data, dict) else 'User'
                module = role_title or 'User'
                target_label = data.get('email') if isinstance(data, dict) else ''
                remarks = 'Account successfully created'
                status = 'Success'
                try:
                    log_transaction('CREATE', module, performer_id, target_label, remarks, status)
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('\nFailed to invoke transaction logger for create: ' + str(target_label) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass

    def edit_user(self, user_id, data):
        role_lower = (data.get("role") or "").lower()
        is_student = 1 if role_lower in ("student", "faculty") else 0

        if role_lower == "student":
            self.model.edit_user(
                user_id=user_id,
                name=data.get("name"),
                email=data.get("email"),
                role=role_lower,
                is_student=is_student,
                student_faculty_id=data.get("student_id"),
                dept_id=data.get("department"),
                prog_id=data.get("course"),
                year_level=data.get("year_level"),
            )
        elif role_lower == "faculty":
            self.model.edit_user(
                user_id=user_id,
                name=data.get("name"),
                email=data.get("email"),
                role=role_lower,
                is_student=is_student,
                student_faculty_id=data.get("student_id"),
                dept_id=data.get("department"),
                prog_id=None,
                year_level=None,
            )
        else:
            self.model.edit_user(
                user_id=user_id,
                name=data.get("name"),
                email=data.get("email"),
                role=role_lower,
                is_student=is_student,
                student_faculty_id=None,
                dept_id=None,
                prog_id=None,
                year_level=None,
            )

        try:
            app_signals.user_list_changed.emit()
        except Exception:
            pass

        try:
            performer_id = data.get('_performed_by') if isinstance(data, dict) else None
            target_label = data.get('email') if isinstance(data, dict) else ''
            module = 'User'
            remarks = 'User updated'
            status = 'Success'
            try:
                log_transaction('UPDATE', module, performer_id, target_label, remarks, status)
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\nFailed to invoke transaction logger for update: ' + str(target_label) + '\n')
                except Exception:
                    pass
        except Exception:
            pass

    def delete_user(self, user_id):
        try:
            self.model.archive_user(user_id)
        except AttributeError:
            self.model.delete_user(user_id)

        try:
            app_signals.user_list_changed.emit()
        except Exception:
            pass

        try:
            try:
                log_transaction('DELETE', 'User', None, str(user_id), 'User deleted', 'Success')
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\nFailed to invoke transaction logger for delete: ' + str(user_id) + '\n')
                except Exception:
                    pass
        except Exception:
            pass

    def get_user_for_edit(self, user_id):
        try:
            raw = self.model.get_user_by_id(user_id)
            if not raw:
                return None

            mapped = {
                "id": raw.get("id"),
                "name": raw.get("name"),
                "email": raw.get("email"),
                "role": raw.get("role"),

                "student_id": str(raw.get("student_faculty_id")) if raw.get("student_faculty_id") is not None else (
                    str(raw.get("student_id")) if raw.get("student_id") is not None else ""
                ),

                "student_faculty_id": str(raw.get("student_faculty_id")) if raw.get("student_faculty_id") is not None else (
                    str(raw.get("student_id")) if raw.get("student_id") is not None else ""
                ),

                "department": "",
                "course": "",

                "dept_id": raw.get("dept_id"),
                "prog_id": raw.get("prog_id"),

                "year_level": raw.get("year_level"),
            }

            try:
                dept_id = raw.get("dept_id") or raw.get("department")
                if dept_id is not None:
                    dept_model = DepartmentModelDB()
                    depts = dept_model.getAllDepartments() or []
                    for d in depts:
                        if d.get('id') == dept_id or d.get('dept_id') == dept_id:
                            mapped['department'] = d.get('name') or d.get('department_name') or str(dept_id)
                            break
                    else:
                        mapped['department'] = str(dept_id)
            except Exception:
                mapped['department'] = str(raw.get("dept_id") or "")

            try:
                prog_id = raw.get("prog_id") or raw.get("course")
                if prog_id is not None:
                    prog_model = ProgramModelDB()
                    progs = prog_model.getAllPrograms() or []
                    for p in progs:
                        if p.get('id') == prog_id or p.get('prog_id') == prog_id:
                            mapped['course'] = p.get('name') or p.get('program_name') or str(prog_id)
                            break
                    else:
                        mapped['course'] = str(prog_id)
            except Exception:
                mapped['course'] = str(raw.get("prog_id") or "")

            return mapped
        except Exception:
            return None

    def validate_user_for_delete(self, user_id):
        try:
            return self.model.get_user_by_id(user_id) is not None
        except Exception:
            return False

    def confirm_logout(self, parent=None) -> bool:
        try:
            try:
                from controllers.logout_popup_controller import LogoutPopupController
                user = None
                try:
                    user = getattr(parent, 'user_data', None) or None
                except Exception:
                    user = None
                popup = LogoutPopupController(parent_window=parent, user=user)
                res = popup.show()
                return bool(res)
            except Exception:
                try:
                    from views.admin_PopUps_view import ConfirmLogoutPopup
                    popup = ConfirmLogoutPopup(parent)
                    res = popup.exec()
                    return bool(res == 1 or res is True)
                except Exception:
                    try:
                        if parent is not None and hasattr(parent, 'show_yes_no'):
                            return bool(parent.show_yes_no('Confirm Logout', 'Are you sure you want to log out?'))
                    except Exception:
                        pass
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('Confirm logout fallback failed - defaulting to Cancel\n')
                    except Exception:
                        pass
                    return False
        except Exception:
            return False
