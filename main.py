# ================================================================
# MAIN.PY - WITH ERROR HANDLING   --- ( no f
# ================================================================
import sys
import os
import traceback
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtGui import QPalette, QColor
from controllers.login_controller import LoginController
from PyQt6.QtCore import Qt
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Defer importing controllers that create QWidget instances until after
# the QApplication is constructed (prevents "Must construct a QApplication before a QWidget").
# The LoginController import is performed below after `app` is created.
# from controllers.admin_dashboard_controller import AdminDashboardController

def exception_hook(exctype, value, tb):
    """Global exception handler to catch all errors"""
    print('=' * 80)
    print('EXCEPTION OCCURRED:')
    print('=' * 80)
    traceback.print_exception(exctype, value, tb)
    print('=' * 80)

    # Show error dialog
    error_msg = ''.join(traceback.format_exception(exctype, value, tb))
    msg_box = QMessageBox()
    msg_box.setIcon(QMessageBox.Icon.Critical)
    msg_box.setWindowTitle("Application Error")
    msg_box.setText("An error occurred:")
    msg_box.setDetailedText(error_msg)
    msg_box.exec()


# Set the exception hook
sys.excepthook = exception_hook

if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)

        # Force light theme
        light_palette = QPalette()
        light_palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        light_palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        light_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(240, 240, 240))
        light_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        light_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        light_palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Link, QColor(0, 86, 179))
        light_palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 215))
        light_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        app.setPalette(light_palette)
        app.setStyle("Fusion")  # Use Fusion style for consistent appearance across platforms

        # Initialize the login controller (which shows login window)
        # Import here to avoid constructing any QWidget at module import time.

        login_controller = LoginController()
        login_controller.show()

        # Listen for global request to show login (e.g., after logout)
        try:
            from utils.app_signals import app_signals
            def _show_login_from_signal():
                try:
                    view = getattr(login_controller, 'view', None)
                    if view is not None:
                        try:
                            if hasattr(view, 'text_email'):
                                try:
                                    view.text_email.clear()
                                    view.text_email.setFocus()
                                except Exception:
                                    pass
                        except Exception:
                            pass
                        try:
                            if hasattr(view, 'text_password'):
                                try:
                                    view.text_password.clear()
                                except Exception:
                                    pass
                        except Exception:
                            pass

                    try:
                        login_controller.show()
                    except Exception:
                        try:
                            if view is not None:
                                view.show()
                        except Exception:
                            pass
                except Exception:
                    pass
            app_signals.show_login.connect(_show_login_from_signal)
        except Exception:
            pass
        # Ensure the window is raised and activated so it appears on top
        try:
            from PyQt6.QtWidgets import QApplication
            from PyQt6.QtCore import QTimer
            def _raise_login():
                try:
                    if getattr(login_controller, 'view', None) is not None:
                        try:
                            login_controller.view.showNormal()
                        except Exception:
                            pass
                        try:
                            login_controller.view.raise_()
                        except Exception:
                            pass
                        try:
                            login_controller.view.activateWindow()
                        except Exception:
                            pass
                except Exception:
                    pass

            QTimer.singleShot(150, _raise_login)
            QApplication.processEvents()
        except Exception:
            pass

        sys.exit(app.exec())

    except Exception as e:
        print("CRITICAL ERROR IN MAIN:")
        print(e)
        traceback.print_exc()