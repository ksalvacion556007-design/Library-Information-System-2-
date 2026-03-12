#controllers/admin_ManageUsers_controller.py


import csv
import os
from utils.csv_utils import write_csv, read_csv
from models.user_model import UserModel
from views.admin_ManageUsers_view import AdminManageUsersView
from views.admin_PopUps_view import AddUserPopup, EditUserPopup, ConfirmDeletePopup
from controllers.admin_PopUps_controller import PopUpsController
from utils.app_signals import app_signals
from models.department_model import DepartmentModelDB
from models.program_model import ProgramModelDB
from controllers.admin_transaction_logger import log_transaction


class AdminManageUsersController:
    """Manage Users controller with live archive/restore updates."""

    def __init__(self, view: AdminManageUsersView, dashboard_controller=None):
        self.view = view
        self.dashboard_controller = dashboard_controller

        self.model = UserModel()
        self.popups_controller = PopUpsController(self.model)

        self._suppress_local_merge = False
        self.archive_view = None
        try:
            AdminArchiveView = self._get_admin_archive_view_class()
            self.archive_view = AdminArchiveView() if AdminArchiveView is not None else None
        except Exception:
            self.archive_view = None

        try:
            self.view._on_edit_clicked = self.open_edit_popup_by_id
        except Exception:
            pass

        # Connect Add / Export / Import buttons
        try:
            self.view.add_admin_btn.clicked.connect(lambda: self.open_add_popup('admin'))
        except Exception:
            pass
        try:
            self.view.add_librarian_btn.clicked.connect(lambda: self.open_add_popup('librarian'))
        except Exception:
            pass
        try:
            self.view.export_btn.clicked.connect(self.export_users_to_csv)
        except Exception:
            pass
        try:
            self.view.import_btn.clicked.connect(self.import_users_from_csv)
        except Exception:
            pass

        # Archive user when "delete" is clicked (soft delete)
        try:
            self.view._on_delete_clicked = self.archive_user
        except Exception:
            pass

        try:
            self.view._on_view_shown = self.load_users_table
        except Exception:
            pass

        try:
            app_signals.user_list_changed.connect(self.load_users_table)
        except Exception:
            pass

        try:
            try:
                app_signals.archive_data_changed.disconnect(self._sync_both_views)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self._sync_both_views)
        except Exception:
            pass

        try:
            self.load_users_table()
        except Exception:
            pass

    def _get_admin_archive_view_class(self):
        try:
            from views.admin_archive_view import AdminArchiveView as _AAV
            return _AAV
        except Exception:
            try:
                from views.admin_Archive_view import AdminArchiveView as _AAV
                return _AAV
            except Exception:
                return None

    def load_users_table(self):
        try:
            users = self.model.get_all_users() or []
            if not users:
                try:
                    if hasattr(self.view, '_all_users'):
                        self.view._all_users = []
                except Exception:
                    pass

            try:
                if not getattr(self, '_suppress_local_merge', False):
                    local = getattr(self.view, '_all_users', None) or []
                    db_ids = {u.get('id') for u in users}

                    for lu in local:
                        try:
                            if lu and lu.get('id') not in db_ids:
                                users.append(lu)
                        except Exception:
                            pass
            except Exception:
                pass

            try:
                self.view.set_users(users)
            except Exception:
                pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to load users: {e}")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Failed to load users: {e}\n")
                except Exception:
                    pass

    def on_manual_refresh(self):
        try:
            
            try:
                self.load_users_table()
            except Exception:
                pass
            try:

                if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                    try:
                        self.view.schedule_sync(lambda: self.load_users_table(), delay_ms=120)
                    except Exception:
                        try:
                            self.load_users_table()
                        except Exception:
                            pass
                else:
                    try:
                        self.load_users_table()
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                if self.dashboard_controller and getattr(self.dashboard_controller, 'archive_controller', None):
                    try:
                        arch_ctrl = self.dashboard_controller.archive_controller
                        if getattr(arch_ctrl, 'view', None) is not None and hasattr(arch_ctrl.view, 'schedule_sync'):
                            arch_ctrl.view.schedule_sync(lambda: arch_ctrl.load_archives(), delay_ms=0)
                        else:
                            arch_ctrl.load_archives()
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass

    def load_archives(self):
        try:
            if self.archive_view is None:
                try:
                    AdminArchiveView = self._get_admin_archive_view_class()
                    self.archive_view = AdminArchiveView() if AdminArchiveView is not None else None
                except Exception:
                    self.archive_view = None

            rows = self.model.get_archived_users() or []
            if self.archive_view is not None:
                try:
                    self.archive_view.set_archives(rows)
                except Exception:
                    pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to load archives: {e}")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Failed to load archives: {e}\n")
                except Exception:
                    pass

    def archive_user(self, user_id):
        if not user_id:
            return

        admin_id = None
        try:
            if self.dashboard_controller and getattr(self.dashboard_controller, 'user_data', None):
                admin_id = self.dashboard_controller.user_data.get('id')
        except Exception:
            admin_id = None

        user_data = None
        try:
            user_data = self.view.get_user_by_id(user_id)
            if user_data:
                user_data = user_data.copy()
        except Exception:
            pass

        try:
            all_users = getattr(self.view, '_all_users', None)
            if isinstance(all_users, list):
                self.view._all_users = [u for u in all_users if u.get('id') != user_id]
                try:
                    self.view._refresh_table()
                except Exception:
                    pass
        except Exception:
            pass

        try:
            self.model.archive_user(user_id, deleted_by=admin_id)
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\nAdminManageUsersController: archived user {user_id}\n")
            except Exception:
                pass
        except Exception as e:
            try:
                self.load_users_table()
            except Exception:
                pass
            try:
                self.view.show_error("Archive Failed", str(e))
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Archive Failed: {e}\n")
                except Exception:
                    pass
            return

        try:
            if self.dashboard_controller and user_data:
                archive_ctrl = getattr(self.dashboard_controller, 'archive_controller', None)
                if archive_ctrl and hasattr(archive_ctrl, 'view'):

                    archive_ctrl.view.add_archive_row(user_data)
                    try:
                        archive_ctrl.view.go_to_last_page()
                    except Exception:
                        pass
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(
                                f"AdminManageUsersController: added archive row for {user_id} to dashboard archive view\n"
                            )
                    except Exception:
                        pass
                        try:
                            if getattr(archive_ctrl, 'view', None) is not None and hasattr(archive_ctrl.view, 'schedule_sync'):
                                archive_ctrl.view.schedule_sync(lambda: archive_ctrl.load_archives(), delay_ms=120)
                            else:
                                archive_ctrl.load_archives()
                        except Exception:
                            try:
                                archive_ctrl.load_archives()
                            except Exception:
                                pass

            try:
                if getattr(self, 'archive_view', None) is not None and hasattr(self.archive_view, 'add_archive_row') and user_data:
                    try:
                        self.archive_view.add_archive_row(user_data)
                    except Exception:
                        try:
                            self.archive_view.set_archives(self.model.get_archived_users() or [])
                        except Exception:
                            pass
            except Exception:
                pass
        except Exception:
            pass

        try:
            if self.dashboard_controller:
                try:
                    self._suppress_local_merge = True
                except Exception:
                    pass
                try:
                    if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                        try:
                            self.view.schedule_sync(lambda: self._sync_both_views(), delay_ms=50)
                        except Exception:
                            try:
                                self._sync_both_views()
                            except Exception:
                                pass
                    else:
                        try:
                            self._sync_both_views()
                        except Exception:
                            pass
                except Exception:
                    pass
                try:
                    if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                        try:
                            self.view.schedule_sync(lambda: setattr(self, '_suppress_local_merge', False), delay_ms=300)
                        except Exception:
                            try:
                                setattr(self, '_suppress_local_merge', False)
                            except Exception:
                                pass
                    else:
                        try:
                            setattr(self, '_suppress_local_merge', False)
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass

        try:
            app_signals.user_list_changed.emit()
        except Exception:
            pass
        try:
            app_signals.archive_data_changed.emit(True)
        except Exception:
            pass
        try:
            app_signals.user_data_changed.emit(True)
        except Exception:
            pass

        try:
            try:
                target_label = ''
                try:
                    target_label = (user_data or {}).get('email') or str(user_id)
                except Exception:
                    target_label = str(user_id)
                log_transaction('ARCHIVE', 'User', admin_id, target_label, 'User archived (is_archived = 1)', 'Success')
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\nFailed to invoke transaction logger for archive: ' + str(user_id) + '\n')
                except Exception:
                    pass
        except Exception:
            pass

        try:
            self.view.show_info("Archived", "User archived successfully.")
        except Exception:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"User archived successfully: {user_id}\n")
            except Exception:
                pass

    def _sync_both_views(self):
        """Sync both Manage Users and Archive views from database."""
        try:

            self.load_users_table()

            if self.dashboard_controller:
                archive_ctrl = getattr(self.dashboard_controller, 'archive_controller', None)
                if archive_ctrl and hasattr(archive_ctrl, 'load_archives'):
                    archive_ctrl.load_archives()
        except Exception:
            pass

    def open_add_popup(self, role):
        """Open popup dialog to add a new user"""
        popup = AddUserPopup(role)

        try:
            dept_model = DepartmentModelDB()
            depts = dept_model.getAllDepartments() or []
            popup.populate_departments(depts)
        except Exception:
            pass

        try:
            prog_model = ProgramModelDB()
            progs = prog_model.getAllPrograms() or []
            popup.populate_programs(progs)
        except Exception:
            pass

        try:
            def _on_dept_changed(dept_id):
                try:
                    prog_model = ProgramModelDB()
                    progs = prog_model.getProgramsByDepartment(dept_id) if dept_id else prog_model.getAllPrograms()
                    popup.populate_programs(progs)
                except Exception:
                    pass

            popup.set_department_changed_callback(_on_dept_changed)
        except Exception:
            pass

        def on_save():
            data = popup.get_input_data()
            try:

                if data['password'] != data['confirm_password']:
                    raise ValueError("Passwords do not match")
                if not data.get('name') or not data.get('email') or not data.get('password'):
                    raise ValueError("All fields are required")

                admin_id = None
                try:
                    if self.dashboard_controller and getattr(self.dashboard_controller, 'user_data', None):
                        admin_id = self.dashboard_controller.user_data.get('id')
                except Exception:
                    admin_id = None

                try:
                    data['_performed_by'] = admin_id
                except Exception:
                    pass
                self.popups_controller.add_user(data)
                popup.accept()

                try:
                    self.view.show_info("Success", "User added successfully!")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write("User added successfully (notification failed)\n")
                    except Exception:
                        pass

                try:
                    if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                        try:
                            self.view.schedule_sync(lambda: self.load_users_table(), delay_ms=0)
                        except Exception:
                            try:
                                self.load_users_table()
                            except Exception:
                                pass
                        if self.dashboard_controller:
                            try:
                                if getattr(self.dashboard_controller, 'dashboard_view', None) is not None and hasattr(self.dashboard_controller.dashboard_view, 'schedule_sync'):
                                    try:
                                        self.dashboard_controller.dashboard_view.schedule_sync(lambda: self.dashboard_controller.update_dashboard_numbers(), delay_ms=0)
                                    except Exception:
                                        try:
                                            self.dashboard_controller.update_dashboard_numbers()
                                        except Exception:
                                            pass
                                else:
                                    try:
                                        self.dashboard_controller.update_dashboard_numbers()
                                    except Exception:
                                        pass
                            except Exception:
                                pass
                            try:
                                app_signals.user_data_changed.emit(True)
                            except Exception:
                                pass
                    else:
                        try:
                            self.load_users_table()
                        except Exception:
                            pass
                        if self.dashboard_controller:
                            try:
                                self.dashboard_controller.update_dashboard_numbers()
                            except Exception:
                                pass
                except Exception:
                    try:
                        self.load_users_table()
                    except Exception:
                        pass
            except Exception as e:
                try:
                    self.view.show_error("Error", str(e))
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Error in on_save_edit: {e}\n")
                    except Exception:
                        pass

        popup.save_btn.clicked.connect(on_save)
        popup.exec()

    def open_edit_popup_by_id(self, user_id):
        """Open popup dialog to edit user by user_id"""
        if not user_id:
            return

        user_data = self.popups_controller.get_user_for_edit(user_id)

        if not user_data:
            try:
                self.view.show_warning("Error", "User not found")
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write("User not found when opening edit popup\n")
                except Exception:
                    pass
            return

        popup = EditUserPopup(user_data)

        try:
            dept_model = DepartmentModelDB()
            depts = dept_model.getAllDepartments() or []
            popup.populate_departments(depts)
            try:
                popup.set_selected_department(user_data.get('dept_id'))
            except Exception:
                pass
        except Exception:
            pass

        try:
            prog_model = ProgramModelDB()
            user_dept = user_data.get('dept_id')
            progs = prog_model.getProgramsByDepartment(user_dept) if user_dept else prog_model.getAllPrograms()
            popup.populate_programs(progs)
            try:
                popup.set_selected_program(user_data.get('prog_id'))
            except Exception:
                pass
        except Exception:
            pass

        try:
            def _on_dept_changed(dept_id):
                try:
                    prog_model = ProgramModelDB()
                    progs = prog_model.getProgramsByDepartment(dept_id) if dept_id else prog_model.getAllPrograms()
                    popup.populate_programs(progs)
                except Exception:
                    pass

            popup.set_department_changed_callback(_on_dept_changed)
        except Exception:
            pass

        def on_save_edit():
            data = popup.get_input_data()
            try:
                if not data.get('name') or not data.get('email'):
                    raise ValueError("Full name and email are required")

                admin_id = None
                try:
                    if self.dashboard_controller and getattr(self.dashboard_controller, 'user_data', None):
                        admin_id = self.dashboard_controller.user_data.get('id')
                except Exception:
                    admin_id = None
                try:
                    data['_performed_by'] = admin_id
                except Exception:
                    pass

                self.popups_controller.edit_user(int(data.get('id') or user_id), data)
                popup.accept()

                try:
                    self.view.show_info("Success", "User updated successfully!")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write("User updated successfully (notification failed)\n")
                    except Exception:
                        pass

                try:
                    if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                        try:
                            self.view.schedule_sync(lambda: self.load_users_table(), delay_ms=0)
                        except Exception:
                            try:
                                self.load_users_table()
                            except Exception:
                                pass
                        if self.dashboard_controller:
                            try:
                                if getattr(self.dashboard_controller, 'dashboard_view', None) is not None and hasattr(self.dashboard_controller.dashboard_view, 'schedule_sync'):
                                    try:
                                        self.dashboard_controller.dashboard_view.schedule_sync(lambda: self.dashboard_controller.update_dashboard_numbers(), delay_ms=0)
                                    except Exception:
                                        try:
                                            self.dashboard_controller.update_dashboard_numbers()
                                        except Exception:
                                            pass
                                else:
                                    try:
                                        self.dashboard_controller.update_dashboard_numbers()
                                    except Exception:
                                        pass
                            except Exception:
                                pass
                    else:
                        try:
                            self.load_users_table()
                        except Exception:
                            pass
                        if self.dashboard_controller:
                            try:
                                self.dashboard_controller.update_dashboard_numbers()
                            except Exception:
                                pass
                except Exception:
                    try:
                        self.load_users_table()
                    except Exception:
                        pass
            except Exception as e:
                try:
                    self.view.show_error("Error", str(e))
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Error in on_save_edit: {e}\n")
                    except Exception:
                        pass

        popup.save_btn.clicked.connect(on_save_edit)
        popup.exec()

    def export_users_to_csv(self):
        """Export all users to CSV - KEEP EXISTING IMPLEMENTATION"""
        try:
            rows = self.model.get_all_users() or []

            if not rows:
                try:
                    self.view.show_info("Export Users", "No users to export.")
                except Exception:
                    try:
                        self.view.show_info("Export Users", "No users to export.")
                    except Exception:
                        try:
                            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                _f.write('No users to export.\n')
                        except Exception:
                            pass
                return

                try:
                    if getattr(self.view, 'get_save_filename', None):
                        filename = self.view.get_save_filename(title="Save Users CSV", default="users_export.csv", file_filter="CSV Files (*.csv)")
                    else:
                        filename = None
                except Exception:
                    filename = None
            if not filename:
                return

            if not str(filename).lower().endswith('.csv'):
                filename = f"{filename}.csv"

            fieldnames = ['name', 'email', 'role', 'created_at']

            out_rows = []
            for r in rows:
                out = {}
                out['name'] = (r.get('name') or r.get('full_name') or r.get('username') or '')
                out['email'] = (r.get('email') or r.get('email_address') or '')
                out['role'] = (r.get('role') or r.get('type') or 'student')

                created = r.get('created_at') or r.get('created') or ''
                try:
                    if isinstance(created, str) and len(created) >= 10:
                        created_date = created.strip()[:10]
                    elif hasattr(created, 'strftime'):
                        created_date = created.strftime('%Y-%m-%d')
                    else:
                        created_date = str(created or '')[:10]
                except Exception:
                    created_date = ''
                out['created_at'] = created_date
                out_rows.append(out)

            try:
                written_path = write_csv(filename, out_rows, fieldnames, encoding='utf-8-sig')
                try:
                    if written_path != filename:

                        try:
                            self.view.show_info("Export Complete", f"Exported {len(out_rows)} users to {written_path} (original path unavailable)")
                        except Exception:
                            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                _f.write(f"Exported {len(out_rows)} users to {written_path} (original path unavailable)\n")
                    else:
                        try:
                            self.view.show_info("Export Complete", f"Exported {len(out_rows)} users to {filename}")
                        except Exception:
                            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                _f.write(f"Exported {len(out_rows)} users to {filename}\n")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Export completed but failed to notify user. Path: {written_path}\n")
                    except Exception:
                        pass
            except PermissionError as e:
                try:
                    self.view.show_error("Export Failed", f"Permission denied writing CSV: {e}\nTry choosing a different folder (e.g., Desktop) or check file permissions.")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Permission denied writing CSV: {e}\n")
                    except Exception:
                        pass
            except Exception as e:
                try:
                    self.view.show_error("Export Failed", f"Failed to write CSV: {e}")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Failed to write CSV: {e}\n")
                    except Exception:
                        pass
        except Exception as e:
            try:
                self.view.show_error("Export Failed", str(e))
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Export Failed: {e}\n")
                except Exception:
                    pass

    def import_users_from_csv(self):
        """Import users from CSV - KEEP EXISTING IMPLEMENTATION"""
        try:
            try:
                if getattr(self.view, 'get_open_filename', None):
                    filename = self.view.get_open_filename(title="Open Users CSV", file_filter="CSV Files (*.csv);;All Files (*)")
                else:
                    filename = None
            except Exception:
                filename = None
            if not filename:
                return

            try:
                rows = read_csv(filename) or []
            except Exception as e:
                try:
                    self.view.show_error("Import Failed", f"Failed to read CSV: {e}")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(f"Failed to read CSV: {e}\n")
                    except Exception:
                        pass
                return

            if not rows:
                try:
                    self.view.show_info("Import Users", "No rows found in CSV.")
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write("No rows found in CSV for import\n")
                    except Exception:
                        pass
                return

            errors = []
            added = 0
            for i, r in enumerate(rows, start=1):
                try:
                    data = {
                        'name': r.get('name') or r.get('full_name') or r.get('username') or '',
                        'email': r.get('email') or r.get('email_address') or '',
                        'password': r.get('password') or r.get('pwd') or '',
                        'confirm_password': r.get('password') or r.get('pwd') or '',
                        'role': r.get('role') or r.get('type') or 'student',
                        'student_id': r.get('student_faculty_id') or r.get('student_id') or r.get('id_display') or '',
                        'department': r.get('department') or r.get('dept_name') or r.get('dept_id') or '',
                        'course': r.get('course') or r.get('prog_name') or r.get('prog_id') or '',
                        'year_level': r.get('year_level') or r.get('year') or ''
                    }

                    if not data['name'] or not data['email']:
                        raise ValueError('Missing name or email')

                    if not data['password']:
                        data['password'] = 'changeme'
                        data['confirm_password'] = 'changeme'

                    admin_id = None
                    try:
                        if self.dashboard_controller and getattr(self.dashboard_controller, 'user_data', None):
                            admin_id = self.dashboard_controller.user_data.get('id')
                    except Exception:
                        admin_id = None
                    try:
                        data['_performed_by'] = admin_id
                    except Exception:
                        pass
                    self.popups_controller.add_user(data)
                    added += 1
                except Exception as e:
                    errors.append((i, str(e)))

            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                    try:
                        self.view.schedule_sync(lambda: self.load_users_table(), delay_ms=50)
                    except Exception:
                        try:
                            self.load_users_table()
                        except Exception:
                            pass
                else:
                    try:
                        self.load_users_table()
                    except Exception:
                        pass
            except Exception:
                pass

            msg = f"Imported {added} users."
            if errors:
                msg += f"\n{len(errors)} rows failed. See details in error log."
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        for idx, err in errors:
                            _f.write(f"Import row {idx} failed: {err}\n")
                except Exception:
                    pass

            try:
                self.view.show_info("Import Complete", msg)
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Import Complete: {msg}\n")
                except Exception:
                    pass
        except Exception as e:
            try:
                self.view.show_error("Import Failed", str(e))
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"Import Failed: {e}\n")
                except Exception:
                    pass
