#controllers/admin_Archive_controller.py


import traceback as _tb
from models.user_model import UserModel
from utils.app_signals import app_signals
from controllers.admin_transaction_logger import log_transaction

try:
    from views.admin_archive_view import AdminArchiveView
except Exception:
    try:
        from views.admin_Archive_view import AdminArchiveView
    except Exception:
        AdminArchiveView = None


class AdminArchiveController:
    def __init__(self, dashboard_controller=None):
        self.model = UserModel()
        self.view = AdminArchiveView()
        self.dashboard_controller = dashboard_controller

        self.view._on_restore_clicked = self._on_restore
        self.view._on_delete_clicked = self._on_delete

        try:
            self.view._on_view_shown = self.load_archives
        except Exception:
            pass

        # Pagination buttons
        try:
            if hasattr(self.view, 'prev_page_btn') and self.view.prev_page_btn is not None:
                self.view.prev_page_btn.clicked.connect(self._prev_page)
            if hasattr(self.view, 'next_page_btn') and self.view.next_page_btn is not None:
                self.view.next_page_btn.clicked.connect(self._next_page)
        except Exception:
            pass

        try:
            app_signals.user_list_changed.connect(self.load_archives)
        except Exception:
            pass

        try:
            try:
                app_signals.archive_data_changed.disconnect(self.load_archives)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self.load_archives)
        except Exception:
            pass

        self.load_archives()

    def show(self):
        try:
            self.load_archives()
            try:
                self.view.show()
            except Exception:
                try:
                    self.view.show()
                except Exception:
                    pass
        except Exception as e:
            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_error'):
                    self.view.show_error("Error", str(e))
                    return
            except Exception:
                pass
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(str(e) + '\n')
            except Exception:
                pass

    def load_archives(self):
        """Load archived users into Archive view."""
        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\nAdminArchiveController.load_archives: start\n')
            except Exception:
                pass
            rows = self.model.get_archived_users() or []
            try:
                self.view.set_archives(rows)
            except Exception:
                pass
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f'AdminArchiveController.load_archives: loaded {len(rows)} rows\n')
            except Exception:
                pass
        except Exception as e:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(_tb.format_exc())
            except Exception:
                pass
            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_error'):
                    self.view.show_error("Error", str(e))
                else:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(str(e) + '\n')
            except Exception:
                pass

    def _on_restore(self, archive_id):
        """Restore user - remove from Archive immediately and add to Manage Users."""
        try:
            user_data = None
            try:
                for archive in self.view._all_archives:
                    if archive.get('id') == archive_id:
                        user_data = archive.copy()
                        break
            except Exception:
                pass

            self.view.remove_archive_by_id(archive_id)

            self.model.restore_user(archive_id)

            if self.dashboard_controller and user_data:
                try:
                    manage_ctrl = None
                    if hasattr(self.dashboard_controller, 'manage_users_controller'):
                        manage_ctrl = self.dashboard_controller.manage_users_controller
                    
                    if manage_ctrl and hasattr(manage_ctrl, 'view'):

                        manage_ctrl.view.add_user_row(user_data)
                except Exception:
                    pass

            try:
                    if self.dashboard_controller:
                        try:
                            if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                self.view.schedule_sync(lambda: self._sync_both_views())
                            else:
                                self._sync_both_views()
                        except Exception:
                            try:
                                self._sync_both_views()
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
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_info'):
                    self.view.show_info("Restored", "User restored successfully.")
                else:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('User restored: ' + str(archive_id) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                try:
                    target_label = (user_data or {}).get('email') or str(archive_id)
                    log_transaction('RESTORE', 'User', None, target_label, 'User restored', 'Success')
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('\nFailed to invoke transaction logger for restore: ' + str(archive_id) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception as e:
            self.load_archives()
            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_error'):
                    self.view.show_error("Restore Failed", str(e))
                else:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(str(e) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

    def _on_delete(self, archive_id):
        """Permanent delete from archive."""
        try:
            self.view.remove_archive_by_id(archive_id)
            self.model.delete_archived_user(archive_id)

            try:
                app_signals.user_list_changed.emit()
            except Exception:
                pass
            try:
                app_signals.archive_data_changed.emit(True)
            except Exception:
                pass

            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_info'):
                    self.view.show_info("Deleted", "Archived record deleted permanently.")
                else:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('Archived record deleted: ' + str(archive_id) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                try:
                    log_transaction('DELETE', 'User', None, str(archive_id), 'Archived record deleted permanently', 'Success')
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('\nFailed to invoke transaction logger for permanent delete: ' + str(archive_id) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception as e:
            self.load_archives()
            try:
                if getattr(self, 'view', None) is not None and hasattr(self.view, 'show_error'):
                    self.view.show_error("Delete Failed", str(e))
                else:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write(str(e) + '\n')
                    except Exception:
                        pass
            except Exception:
                pass

    def _sync_both_views(self):
        """Sync both Manage Users and Archive views from database."""
        try:
            self.load_archives()

            if self.dashboard_controller:
                if hasattr(self.dashboard_controller, 'load_users_table'):
                    self.dashboard_controller.load_users_table()
                elif hasattr(self.dashboard_controller, 'manage_users_controller'):
                    manage_ctrl = self.dashboard_controller.manage_users_controller
                    if hasattr(manage_ctrl, 'load_users_table'):
                        manage_ctrl.load_users_table()
        except Exception:
            pass

    def _next_page(self):
        try:
            self.view._next_page()
        except Exception:
            pass

    def _prev_page(self):
        try:
            self.view._prev_page()
        except Exception:
            pass