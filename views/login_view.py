#login_view

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QPushButton,
    QHBoxLayout, QVBoxLayout, QFrame, QSizePolicy
)
from PyQt6.QtGui import QFont, QPixmap, QPainter, QPainterPath, QAction, QIcon, QImage
from PyQt6.QtCore import Qt


class RoundedLabel(QLabel):
    """Custom QLabel with rounded corners for the logo"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.radius = 0

    def setRadius(self, radius):
        self.radius = radius
        self.update()

    def paintEvent(self, event):
        if self.pixmap() and not self.pixmap().isNull():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

            path = QPainterPath()
            path.addRoundedRect(0, 0, self.width(), self.height(), self.radius, self.radius)
            painter.setClipPath(path)
            painter.drawPixmap(self.rect(), self.pixmap())
        else:
            super().paintEvent(event)


class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Library System - Login")
        self.setMinimumSize(900, 650)
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #e8f4f8, stop:0.5 #f0f8ff, stop:1 #e0f2f7);
            }
        """)

        # Central widget
        self.central_widget = QWidget()
        self.central_widget.setStyleSheet("background: transparent;")
        self.setCentralWidget(self.central_widget)

        # --- Create widgets first ---
        # Logo
        self.logo = RoundedLabel()
        pixmap = self._load_logo_pixmap("Picture1.png")
        self.logo.setPixmap(pixmap)
        self.logo.setScaledContents(True)
        self.logo.setMinimumSize(260, 260)
        self.logo.setMaximumSize(320, 320)
        self.logo.setRadius(16)
        self.logo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        # Login panel
        self.login_panel = QFrame()
        self.login_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 20px;
                border: 1px solid rgba(0, 86, 179, 0.1);
            }
        """)
        self.login_panel.setGraphicsEffect(self._create_shadow())
        self.login_panel.setMinimumWidth(420)
        self.login_panel.setMaximumWidth(600)
        self.login_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # --- Layout ---
        main_layout = QHBoxLayout(self.central_widget)
        main_layout.setContentsMargins(80, 60, 80, 60)
        main_layout.setSpacing(40)

        # Left container for logo (nudge right by sizing)
        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.addStretch()
        left_layout.addWidget(self.logo, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        left_layout.addStretch()
        left_container.setFixedWidth(360)
        main_layout.addWidget(left_container, stretch=0)

        # Right container for login panel
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addStretch()
        right_layout.addWidget(self.login_panel, alignment=Qt.AlignmentFlag.AlignCenter)
        right_layout.addStretch()
        main_layout.addWidget(right_container, stretch=1)

        # --- Panel content ---
        panel_layout = QVBoxLayout(self.login_panel)
        panel_layout.setContentsMargins(60, 50, 60, 50)
        panel_layout.setSpacing(18)

        # (Removed large headline label to keep a cleaner panel)

        # EMAIL
        self.label_email = QLabel("Email:")
        self.label_email.setFont(QFont("Poppins", 13, QFont.Weight.Medium))
        self.label_email.setStyleSheet("color: #2c3e50; margin-top: 8px; background-color: white; padding: 0 8px; border: none;")
        self.label_email.setAlignment(Qt.AlignmentFlag.AlignLeft)
        panel_layout.addWidget(self.label_email)

        self.text_email = QLineEdit()
        self.text_email.setFont(QFont("Poppins", 13))
        self.text_email.setMinimumHeight(48)
        self.text_email.setPlaceholderText("Enter your email")
        self.text_email.setStyleSheet("""
            QLineEdit {
                color: #2c3e50;
                background-color: #f8f9fa;
                border: 2px solid #e0e6ed;
                border-radius: 10px;
                padding: 10px 15px;
            }
            QLineEdit:focus {
                border: 2px solid #0056b3;
                background-color: white;
            }
            QLineEdit:hover {
                border: 2px solid #0d6efd;
            }
        """)
        panel_layout.addWidget(self.text_email)

        # PASSWORD
        self.label_password = QLabel("Password:")
        self.label_password.setFont(QFont("Poppins", 13, QFont.Weight.Medium))
        self.label_password.setStyleSheet("color: #2c3e50; margin-top: 5px; background-color: white; padding: 0 8px; border: none;")
        self.label_password.setAlignment(Qt.AlignmentFlag.AlignLeft)
        panel_layout.addWidget(self.label_password)

        self.text_password = QLineEdit()
        self.text_password.setFont(QFont("Poppins", 13))
        self.text_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.text_password.setMinimumHeight(48)
        self.text_password.setPlaceholderText("Enter your password")
        self.text_password.setStyleSheet("""
            QLineEdit {
                color: #2c3e50;
                background-color: #f8f9fa;
                border: 2px solid #e0e6ed;
                border-radius: 10px;
                padding: 10px 15px;
            }
            QLineEdit:focus {
                border: 2px solid #0056b3;
                background-color: white;
            }
            QLineEdit:hover {
                border: 2px solid #0d6efd;
            }
        """)
        self._add_password_toggle(self.text_password)
        panel_layout.addWidget(self.text_password)

        panel_layout.addStretch()

        # Buttons layout
        button_layout = QVBoxLayout()
        button_layout.setSpacing(12)

        self.login_btn = QPushButton("LOG IN")
        self.login_btn.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        self.login_btn.setFixedHeight(55)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0056b3, stop:1 #0d6efd);
                color: white;
                border-radius: 12px;
                border: none;
                font-weight: 600;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #004494, stop:1 #0b5ed7);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #003875, stop:1 #0952bc);
            }
        """)
        button_layout.addWidget(self.login_btn)

        self.register_btn = QPushButton("Register New User")
        self.register_btn.setFont(QFont("Poppins", 12, QFont.Weight.Medium))
        self.register_btn.setFixedHeight(50)
        self.register_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.register_btn.setStyleSheet("""
            QPushButton {
                background-color: #f0f4f8;
                color: #0056b3;
                border-radius: 12px;
                border: 2px solid #e0e6ed;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #e8f0fe;
                border: 2px solid #0056b3;
            }
            QPushButton:pressed {
                background-color: #d6e4f7;
            }
        """)
        button_layout.addWidget(self.register_btn)

        panel_layout.addLayout(button_layout)

    def _create_shadow(self):
        """Create drop shadow effect for modern UI"""
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        from PyQt6.QtGui import QColor
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 86, 179, 40))
        return shadow

    def show_preferred(self):
        """Show the window preferring the screen's available geometry (resizable),
        falling back to maximize or normal show if necessary.
        """
        try:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen()
            if screen is not None:
                try:
                    rect = screen.availableGeometry()
                    self.setGeometry(rect)
                    self.showNormal()
                    return
                except Exception:
                    pass

            try:
                self.showMaximized()
            except Exception:
                try:
                    self.show()
                except Exception:
                    pass
        except Exception:
            try:
                self.show()
            except Exception:
                pass

    def _add_password_toggle(self, line_edit: QLineEdit):
        def _icon_eye(show: bool) -> QIcon:
            size = 24
            pm = QPixmap(size, size)
            pm.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pm)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # local imports to avoid top-level changes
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

    def _load_logo_pixmap(self, path: str, tolerance: int = 12) -> QPixmap:
        """Load an image and make near-white background pixels transparent.

        This helps when the source PNG/JPG contains a white box around the logo.
        """
        pm = QPixmap(path)
        if pm.isNull():
            return pm

        img = pm.toImage().convertToFormat(QImage.Format.Format_ARGB32)
        w = img.width()
        h = img.height()

        for y in range(h):
            for x in range(w):
                col = img.pixelColor(x, y)
                # treat near-white as background
                if (col.alpha() > 0 and
                        col.red() >= 255 - tolerance and
                        col.green() >= 255 - tolerance and
                        col.blue() >= 255 - tolerance):
                    col.setAlpha(0)
                    img.setPixelColor(x, y, col)

        return QPixmap.fromImage(img)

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


if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec())
