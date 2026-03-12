#controllers/logout_popup_controller.py

from models.logout_model import LogoutModel
from views.logout_popup_view import LogoutPopupView


class LogoutPopupController:
    def __init__(self, parent_window=None, user: dict | None = None):
        self.parent_window = parent_window
        self.user = user or {}
        self.model = LogoutModel()
        self.view = LogoutPopupView(parent=parent_window, user_name=self.user.get('name'))

        self._result = False
        self.view.confirm_btn.clicked.connect(self._on_confirm)
        self.view.cancel_btn.clicked.connect(self._on_cancel)

    def show(self) -> bool:
        """Show the dialog (modal). Returns True if logout confirmed and performed."""
        self._result = False
        self.view.exec()
        return self._result

    def _on_confirm(self):
        user_id = self.user.get('id')
        ok = False
        try:
            ok = self.model.logout_user(user_id)
        except Exception:
            ok = False

        self._result = bool(ok)
        if ok and self.parent_window:
            try:
                self.parent_window.close()
            except Exception:
                pass
        try:
            from utils.app_signals import app_signals
            try:
                app_signals.show_login.emit()
            except Exception:
                pass
        except Exception:
            pass

        self.view.accept()

    def _on_cancel(self):
        self._result = False
        self.view.reject()
