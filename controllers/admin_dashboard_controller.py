#controllers/admin_dashboard_controller.py


from typing import Optional
from utils.app_signals import app_signals
import traceback


class AdminDashboardController:
    def __init__(self, user_data: dict):
        self.user_data = user_data or {}
        self.user_model = None
        self.dashboard_view = None

        self.manage_users_controller = None
        self.reports_controller = None
        self.archive_controller = None

        self._counts_cache = {'librarians': 0, 'students': 0, 'faculties': 0}

        self._create_view()
        self._create_children()

        try:
            self.update_dashboard_numbers()
        except Exception:
            pass
        try:
            if self.dashboard_view is not None:
                try:
                    self.dashboard_view.set_current_page(self.dashboard_view.dashboard_page)
                except Exception:
                    pass
                try:
                    self.dashboard_view.highlight_menu_button(self.dashboard_view.dashboard_btn)
                except Exception:
                    pass
        except Exception:
            pass

    def _create_view(self):
        try:
            from views.admin_dashboard_view import AdminDashboardView
            self.dashboard_view = AdminDashboardView(self.user_data)
        except Exception:
            self.dashboard_view = None

        try:
            if self.dashboard_view is not None:
                self.dashboard_view.connect_sidebar_buttons(self)
        except Exception:
            pass

    def _create_children(self):
        try:
            from models.user_model import UserModel
            self.user_model = UserModel()
        except Exception:
            self.user_model = None

        try:
            if self.dashboard_view is not None and getattr(self.dashboard_view, 'set_get_users_callback', None):
                def _get_users_for_role(role):
                    try:
                        all_users = self.user_model.get_all_users() or []
                        return [
                            u for u in all_users
                            if (u.get('role') or '').strip().lower() == (role or '').strip().lower()
                        ]
                    except Exception:
                        return []
                try:
                    self.dashboard_view.set_get_users_callback(_get_users_for_role)
                except Exception:
                    pass
        except Exception:
            pass

        try:
            from views.admin_ManageUsers_view import AdminManageUsersView
            from controllers.admin_ManageUsers_controller import AdminManageUsersController
            mv = AdminManageUsersView()
            self.manage_users_controller = AdminManageUsersController(mv, dashboard_controller=self)
            try:
                if self.dashboard_view is not None:
                    self.dashboard_view.add_page(mv)
            except Exception:
                pass
        except Exception:
            self.manage_users_controller = None

        try:
            from controllers.admin_Reports_controller import AdminReportsController
            self.reports_controller = AdminReportsController(self.user_model, dashboard_controller=self)
            try:
                if self.dashboard_view is not None and getattr(self.reports_controller, 'view', None) is not None:
                    self.dashboard_view.add_page(self.reports_controller.view)
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('\nFailed to add Reports view to dashboard stack:\n')
                        _f.write(traceback.format_exc())
                except Exception:
                    pass
        except Exception:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\nFailed to initialize AdminReportsController:\n')
                    _f.write(traceback.format_exc())
            except Exception:
                pass
            self.reports_controller = None

        try:
            from controllers.admin_Archive_controller import AdminArchiveController
            self.archive_controller = AdminArchiveController(dashboard_controller=self)
            try:
                if self.dashboard_view is not None and getattr(self.archive_controller, 'view', None) is not None:
                    self.dashboard_view.add_page(self.archive_controller.view)
            except Exception:
                pass
        except Exception:
            self.archive_controller = None

        try:
            app_signals.user_list_changed.connect(self._on_user_list_changed)
        except Exception:
            pass

        try:
            try:
                app_signals.user_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.user_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.book_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.book_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.borrowing_data_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.borrowing_data_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.inventory_stats_changed.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.inventory_stats_changed.connect(self._on_realtime_update)
        except Exception:
            pass
        try:
            try:
                app_signals.transaction_logged.disconnect(self._on_realtime_update)
            except Exception:
                pass
            app_signals.transaction_logged.connect(self._on_realtime_update)
        except Exception:
            pass

        try:
            if getattr(self, 'dashboard_view', None) is not None:
                try:

                    self.dashboard_view.show_role_report.connect(self._on_show_role_report)
                except Exception:
                    pass
        except Exception:
            pass

    def show(self):
        """Show the dashboard view (safe no-op if view missing)."""
        try:
            if getattr(self, 'dashboard_view', None) is None:
                return
            try:
                self.dashboard_view.showMaximized()
            except Exception:
                try:
                    self.dashboard_view.show()
                except Exception:
                    pass
        except Exception:
            pass

    def _on_user_list_changed(self):
        """
        Real-time sync when users are added/edited/deleted:
        """
        try:
            try:
                self.update_dashboard_numbers()
            except Exception:
                pass

            try:
                if self.dashboard_view is not None:
                    self.dashboard_view.update_chart()
            except Exception:
                pass

            try:
                if getattr(self, 'reports_controller', None) is not None:
                    try:
                        self.reports_controller.set_data()
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass

    def _on_realtime_update(self, _=None):
        """Unified handler for realtime signals to update dashboard numbers and reports."""
        try:
            try:
                self.update_dashboard_numbers()
            except Exception:
                pass
            try:
                if getattr(self, 'dashboard_view', None) is not None:
                    self.dashboard_view.update_chart()
            except Exception:
                pass
            try:
                if getattr(self, 'reports_controller', None) is not None:
                    self.reports_controller.set_data()
            except Exception:
                pass
        except Exception:
            pass

    def show_dashboard(self):
        try:
            if self.dashboard_view is None:
                return
            try:
                self.dashboard_view.set_current_page(self.dashboard_view.dashboard_page)
            except Exception:
                pass

            try:
                self.update_dashboard_numbers()
            except Exception:
                pass
            try:
                self.dashboard_view.highlight_menu_button(self.dashboard_view.dashboard_btn)
            except Exception:
                pass
        except Exception:
            pass

    def show_manage_users(self):
        try:
            if not self.manage_users_controller:
                return
            try:
                self.dashboard_view.set_current_page(self.manage_users_controller.view)
            except Exception:
                pass
            try:
                self.dashboard_view.highlight_menu_button(self.dashboard_view.manage_users_btn)
            except Exception:
                pass
            try:
                self.manage_users_controller.load_users_table()
            except Exception:
                pass
        except Exception:
            pass

    def show_reports(self):
        try:

            if not self.reports_controller:
                try:
                    from controllers.admin_Reports_controller import AdminReportsController
                    self.reports_controller = AdminReportsController(self.user_model, dashboard_controller=self)
                    if self.dashboard_view is not None and getattr(self.reports_controller, 'view', None) is not None:
                        try:
                            self.dashboard_view.add_page(self.reports_controller.view)
                        except Exception:
                            pass
                except Exception:

                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('\nAdminDashboardController: failed to create ReportsController\n')
                    except Exception:
                        pass

                    try:
                        try:
                            with open('error_log.txt', 'r', encoding='utf-8') as _f:
                                lines = _f.read().splitlines()
                                tail = '\n'.join(lines[-200:])
                        except Exception:
                            tail = 'Unable to read error_log.txt'
                        if self.dashboard_view is not None and hasattr(self.dashboard_view, 'show_detailed_error'):
                            try:
                                self.dashboard_view.show_detailed_error(
                                    'Reports Error',
                                    'Failed to open Reports page. See error details for more information.',
                                    tail
                                )
                            except Exception:
                                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                    _f.write('\nReports Error: failed to display dialog\n')
                                    _f.write(tail + '\n')
                        else:
                            try:
                                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                                    _f.write('\nReports Error: ' + tail + '\n')
                            except Exception:
                                pass
                    except Exception:
                        pass
                    return

            try:
                self.dashboard_view.set_current_page(self.reports_controller.view)
            except Exception:
                pass
            try:
                self.dashboard_view.highlight_menu_button(self.dashboard_view.reports_btn)
            except Exception:
                pass
            try:
                self.reports_controller.set_data()
            except Exception:
                pass

            try:
                self.update_dashboard_numbers()
            except Exception:
                pass

        except Exception:
            pass

    def show_archive(self):
        try:
            if self.archive_controller and getattr(self.archive_controller, 'view', None) is not None:
                try:
                    self.dashboard_view.set_current_page(self.archive_controller.view)
                except Exception:
                    pass
                try:
                    self.dashboard_view.highlight_menu_button(self.dashboard_view.archive_btn)
                except Exception:
                    pass
                try:
                    self.archive_controller.load_archives()
                except Exception:
                    pass
        except Exception:
            pass

    def on_logout(self):
        try:
            confirm = False
            try:
                from controllers.admin_PopUps_controller import PopUpsController

                try:
                    model = self.user_model
                    if model is None:
                        from models.user_model import UserModel
                        model = UserModel()
                except Exception:
                    model = None
                pop = PopUpsController(model)
                confirm = pop.confirm_logout(parent=self.dashboard_view)
            except Exception:
                confirm = False

            if confirm:
                try:
                    if self.dashboard_view is not None:
                        try:
                            self.dashboard_view.close()
                        except Exception:
                            try:
                                self.dashboard_view.hide()
                            except Exception:
                                pass
                except Exception:
                    pass
            else:

                try:
                    if self.dashboard_view is not None:
                        try:
                            self.dashboard_view.raise_()
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass

    def update_dashboard_numbers(self):
        try:
            if not self.user_model or not self.dashboard_view:
                return

            librarians = self.user_model.get_user_count('librarian') or 0
            students = self.user_model.get_user_count('student') or 0
            faculties = self.user_model.get_user_count('faculty') or 0

            try:
                self._counts_cache = {
                    'librarians': int(librarians or 0),
                    'students': int(students or 0),
                    'faculties': int(faculties or 0),
                }
            except Exception:
                pass

            try:
                self.dashboard_view.update_user_counts(librarians, students, faculties)
            except Exception:
                pass
            try:
                self.dashboard_view.update_chart_data(librarians, students, faculties)
            except Exception:
                pass
        except Exception:
            pass

    def set_dashboard_counts(self, librarians: int, students: int, faculties: int, total: int | None = None):
        try:
            if not getattr(self, 'dashboard_view', None):
                return

            try:
                librarians = int(librarians or 0)
            except Exception:
                librarians = 0
            try:
                students = int(students or 0)
            except Exception:
                students = 0
            try:
                faculties = int(faculties or 0)
            except Exception:
                faculties = 0

            try:
                self._counts_cache = {
                    'librarians': librarians,
                    'students': students,
                    'faculties': faculties,
                }
            except Exception:
                pass

            try:
                self.dashboard_view.update_user_counts(librarians, students, faculties)
            except Exception:
                pass
            try:
                self.dashboard_view.update_chart_data(librarians, students, faculties)
            except Exception:
                pass
        except Exception:
            pass

    def _on_show_role_report(self, role_label: str):
        try:
            if not self.user_model or not self.dashboard_view:
                return

            rl = (role_label or '').strip().lower()
            if 'librar' in rl:
                role_key = 'librarian'
            elif 'student' in rl:
                role_key = 'student'
            elif 'facult' in rl or 'faculty' in rl:
                role_key = 'faculty'
            else:
                role_key = rl.rstrip('s')

            users = []
            try:
                all_users = self.user_model.get_all_users() or []
                for u in all_users:
                    try:
                        r = (u.get('role') or '').strip().lower()
                    except Exception:
                        r = ''
                    if r == role_key:
                        users.append(u)
            except Exception:
                users = []

            try:
                self.dashboard_view.show_stat_report(role_key, users)
            except Exception:
                pass
        except Exception:
            pass

    def load_users_table(self):
        try:
            if self.manage_users_controller:
                self.manage_users_controller.load_users_table()
        except Exception:
            pass
