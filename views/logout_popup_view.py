#logout_popup_view.py

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout, QPushButton, QGraphicsDropShadowEffect
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QPoint


class LogoutPopupView(QDialog):
    def __init__(self, parent=None, user_name: str | None = None):
        super().__init__(parent)
        self.setWindowTitle("Sign out")
        self.setModal(True)
        self.setFixedSize(420, 170)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        # Card-like background + shadow
        self.setStyleSheet("background-color: transparent;")
        effect = QGraphicsDropShadowEffect(self)
        effect.setBlurRadius(24)
        effect.setXOffset(0)
        effect.setYOffset(8)
        effect.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(effect)

        container = QVBoxLayout()
        container.setContentsMargins(0, 0, 0, 0)
        container.setSpacing(0)
        self.setLayout(container)

        card = QVBoxLayout()
        card_widget = QLabel()
        card_widget.setStyleSheet("background-color: white;")
        card_widget.setContentsMargins(16, 16, 16, 16)
        card_widget.setLayout(card)

        container.addWidget(card_widget)

        # Header row with centered title
        header_row = QHBoxLayout()
        title = QLabel("Sign out")
        title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        header_row.addStretch()
        header_row.addWidget(title)
        header_row.addStretch()
        card.addLayout(header_row)

        # Message
        name = user_name or ""
        msg = QLabel(f"Are you sure you want to sign out {name}?")
        msg.setWordWrap(True)
        msg.setFont(QFont("Poppins", 10))
        msg.setStyleSheet("color: #374151;")
        msg.setContentsMargins(4, 8, 4, 8)
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card.addWidget(msg)

        # Buttons: place Sign Out at left, Cancel at right. Center text and fonts.
        btn_row = QHBoxLayout()

        # Sign Out (Logout) - red
        self.confirm_btn = QPushButton("Sign Out")
        self.confirm_btn.setFixedHeight(36)
        self.confirm_btn.setFont(QFont("Poppins", 10, QFont.Weight.DemiBold))
        self.confirm_btn.setStyleSheet("""
            QPushButton { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:1 #b91c1c); color: white; border: none; border-radius: 6px; padding: 6px 18px; text-align: center; }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #b91c1c, stop:1 #991217); }
        """)

        # Cancel - neutral grey
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedHeight(36)
        self.cancel_btn.setFont(QFont("Poppins", 10))
        self.cancel_btn.setStyleSheet("""
            QPushButton { background: #e5e7eb; color: #111827; border: none; border-radius: 6px; padding: 6px 18px; text-align: center; }
            QPushButton:hover { background: #d1d5db; }
        """)

        # Layout: center both buttons horizontally
        btn_row.addStretch()
        btn_row.addWidget(self.confirm_btn)
        btn_row.addSpacing(16)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()

        card.addLayout(btn_row)

    def showEvent(self, event):
        # center over parent if available
        try:
            parent = self.parent()
            if parent is not None:
                parent_geo = parent.frameGeometry()
                parent_center = parent_geo.center()
                self.move(parent_center - self.rect().center())
            else:
                screen = self.screen() or None
                if screen:
                    screen_geo = screen.availableGeometry()
                    center = screen_geo.center()
                    self.move(center - self.rect().center())
        except Exception:
            pass
        super().showEvent(event)
