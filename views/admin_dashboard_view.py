#views/admin_dashboard_view.py

from PyQt6.QtCore import Qt, QRect, pyqtSignal, QTimer
from utils.app_signals import app_signals
from PyQt6.QtGui import (
    QPixmap, QFont, QPainter, QPainterPath, QColor, QPen, QLinearGradient
)
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QScrollArea, QStackedWidget,
    QDialog, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtWidgets import QHBoxLayout as _QHBoxLayout


class RoundedIcon(QLabel):
    def __init__(self, parent=None, radius=25):
        super().__init__(parent)
        self.radius = radius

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

class RoundedLogo(QLabel):
    def __init__(self, parent=None, radius=15):
        super().__init__(parent)
        self.radius = radius

    def paintEvent(self, event):
        if self.pixmap() and not self.pixmap().isNull():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

            radius = min(self.radius, self.width() / 2, self.height() / 2)
            path = QPainterPath()
            path.addRoundedRect(0, 0, self.width(), self.height(), radius, radius)
            painter.setClipPath(path)
            painter.drawPixmap(self.rect(), self.pixmap())
        else:
            super().paintEvent(event)

class ChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(400)

        self.librarians = 0
        self.students = 0
        self.faculties = 0

    def set_data(self, librarians, students, faculties):
        """Update chart data"""
        self.librarians = librarians
        self.students = students
        self.faculties = faculties
        self.update()  

    def paintEvent(self, event):
        """Draw the professional 2D clustered column chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        colors = {
            'librarians': QColor("#1e88e5"),
            'students': QColor("#1e88e5"),
            'faculties': QColor("#1e88e5"),
            'grid': QColor("#e8e8f0"),
            'text': QColor("#2d2848"),
            'axis': QColor("#6b6b80"),
            'bg': QColor("#ffffff")
        }

        painter.fillRect(self.rect(), colors['bg'])

        width = self.width()
        height = self.height()

        margin_left = 90
        margin_right = 50
        margin_top = 70
        margin_bottom = 90

        chart_width = width - margin_left - margin_right
        chart_height = height - margin_top - margin_bottom

        max_value = max(self.librarians, self.students, self.faculties, 1)
        scale_factor = chart_height / (max_value * 1.2)

        painter.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        painter.setPen(colors['text'])
        title_rect = QRect(0, 15, width, 40)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, "User Distribution by Role")

        painter.setPen(QPen(colors['grid'], 1.5))
        num_grid_lines = 6
        for i in range(num_grid_lines + 1):
            y = margin_top + (chart_height * i / num_grid_lines)
            painter.drawLine(int(margin_left), int(y), int(margin_left + chart_width), int(y))

            value = int(max_value * (1 - i / num_grid_lines))
            painter.setFont(QFont("Arial", 10))
            painter.setPen(colors['axis'])
            label_rect = QRect(10, int(y - 10), margin_left - 20, 20)
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(value))

        painter.save()
        painter.translate(25, margin_top + chart_height / 2)
        painter.rotate(-90)
        painter.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        painter.setPen(colors['text'])
        painter.drawText(-100, 0, 200, 30, Qt.AlignmentFlag.AlignCenter, "Number of Users")
        painter.restore()

        painter.setPen(QPen(colors['axis'], 2.5))
        painter.drawLine(margin_left, margin_top, margin_left, margin_top + chart_height)
        painter.drawLine(margin_left, margin_top + chart_height, margin_left + chart_width, margin_top + chart_height)

        bar_width = 90
        spacing = (chart_width - (3 * bar_width)) / 4

        bars_data = [
            ('Librarians', self.librarians, colors['librarians'], spacing + bar_width / 2),
            ('Students', self.students, colors['students'], 2 * spacing + 1.5 * bar_width),
            ('Faculty', self.faculties, colors['faculties'], 3 * spacing + 2.5 * bar_width)
        ]

        for label, value, base_color, x_center in bars_data:
            bar_height = value * scale_factor
            x = margin_left + x_center - bar_width / 2
            y = margin_top + chart_height - bar_height

            gradient = QLinearGradient(x, y, x, y + bar_height)
            gradient.setColorAt(0, base_color.lighter(110))
            gradient.setColorAt(1, base_color)

            painter.setBrush(gradient)
            painter.setPen(QPen(base_color.darker(120), 1))
            painter.drawRoundedRect(int(x), int(y), int(bar_width), int(bar_height), 5, 5)

            painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            value_rect = QRect(int(x), int(y - 30), int(bar_width), 25)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, 240))
            painter.drawRoundedRect(value_rect, 4, 4)

            painter.setPen(colors['text'])
            painter.drawText(value_rect, Qt.AlignmentFlag.AlignCenter, str(value))

            painter.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            painter.setPen(colors['text'])
            label_rect = QRect(int(x - 25), int(margin_top + chart_height + 15), int(bar_width + 50), 50)
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, label)

class AdminDashboardView(QWidget):
    show_role_report = pyqtSignal(str)

    def __init__(self, user_data: dict):
        super().__init__()
        self.user_data = user_data

        self._open_report_dialog = None
        self._open_report_table = None
        self._open_report_role = None
        self._open_report_title = None 
        self._get_users_callback = None

        try:
            app_signals.user_list_changed.connect(self._on_user_list_changed)
        except Exception:
            pass

        try:
            self.setWindowTitle("Admin Dashboard")
            self.setMinimumSize(1000, 700)
            try:
                self.setWindowFlag(Qt.WindowType.Window, True)
            except Exception:
                pass
        except Exception:
            pass

        self._user_counts = {'librarians': 0, 'students': 0, 'faculties': 0}

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        try:
            self._build_sidebar()
            main_layout.addWidget(self.sidebar)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setFrameShape(QFrame.Shape.NoFrame)
            scroll_area.setStyleSheet("QScrollArea { border: none; background-color: #f7f7fc; }")

            container = QWidget()
            scroll_area.setWidget(container)

            self.content_layout = QVBoxLayout(container)
            self.content_layout.setContentsMargins(35, 20, 35, 20)
            self.content_layout.setSpacing(12)

            self.stack = QStackedWidget()
            self.stack.addWidget(scroll_area)
            self.dashboard_page = scroll_area

            main_layout.addWidget(self.stack, stretch=1)

            self._build_main_content()
        except Exception:
            pass

    def highlight_menu_button(self, active_button):
        default_ss = """
            QPushButton {
                background-color: #e9eef6;
                color: #0b1226;
                border: none;
                border-radius: 8px;
                text-align: left;
                padding-left: 14px;
            }
            QPushButton:hover { background-color: #d7e0ee; }
        """
        active_ss = """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1e88e5, stop:1 #1976d2);
                color: white;
                border: none;
                border-radius: 8px;
                text-align: left;
                padding-left: 14px;
                font-weight: 600;
            }
        """
        for btn in getattr(self, 'menu_buttons', []):
            try:
                if btn is active_button:
                    btn.setStyleSheet(active_ss)
                else:
                    btn.setStyleSheet(default_ss)
            except Exception:
                pass

    def _build_sidebar(self):
        from PyQt6.QtWidgets import QWidget, QVBoxLayout

        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("background-color: #e9eef6;")

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 18, 20, 18)
        sidebar_layout.setSpacing(12)

        self.profile_icon = RoundedIcon(radius=12)
        try:
            self.profile_icon.setPixmap(QPixmap("Picture1.png"))
            self.profile_icon.setScaledContents(True)
        except Exception:
            pass

        self.profile_icon.setFixedSize(50, 50)
        self.profile_icon.setStyleSheet("background: transparent; border-radius: 12px;")
        sidebar_layout.addWidget(self.profile_icon, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.sidebar_name_label = QLabel(self.user_data.get("name", "Admin Name"))
        self.sidebar_name_label.setFont(QFont("Poppins", 11))
        self.sidebar_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.sidebar_name_label)

        self.sidebar_email_label = QLabel(self.user_data.get("email", "admin@example.com"))
        self.sidebar_email_label.setFont(QFont("Poppins", 9))
        self.sidebar_email_label.setStyleSheet("color: gray;")
        self.sidebar_email_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.sidebar_email_label)

        sidebar_layout.addSpacing(18)

        self.dashboard_btn = QPushButton("Dashboard")
        self.manage_users_btn = QPushButton("Manage Users")
        self.reports_btn = QPushButton("Reports")
        self.archive_btn = QPushButton("Archive")
        self.logout_btn = QPushButton("Logout")

        self.menu_buttons = [
            self.dashboard_btn, self.manage_users_btn, self.reports_btn,
            self.archive_btn, self.logout_btn
        ]

        for btn in self.menu_buttons:
            btn.setFont(QFont("Poppins", 10))
            btn.setFixedHeight(44)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e9eef6;
                    color: #0b1226;
                    border: none;
                    border-radius: 8px;
                    text-align: left;
                    padding-left: 14px;
                }
                QPushButton:hover { background-color: #d7e0ee; }
            """)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

    def connect_sidebar_buttons(self, controller):
        try:
            self.dashboard_btn.clicked.connect(controller.show_dashboard)
        except Exception:
            pass
        try:
            self.manage_users_btn.clicked.connect(controller.show_manage_users)
        except Exception:
            pass
        try:
            self.reports_btn.clicked.connect(controller.show_reports)
        except Exception:
            pass
        try:
            self.archive_btn.clicked.connect(controller.show_archive)
        except Exception:
            pass
        try:
            self.logout_btn.clicked.connect(controller.on_logout)
        except Exception:
            pass

    def _build_main_content(self):
        top_bar = QHBoxLayout()

        left_spacer = QWidget()
        left_spacer.setFixedSize(60, 60)
        top_bar.addWidget(left_spacer)

        top_bar.addStretch()

        self.dashboard_title = QLabel("DASHBOARD")
        from views import style_header
        style_header(self.dashboard_title, color="#1e88e5", font_family="Arial", size=36)
        self.dashboard_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(self.dashboard_title)

        top_bar.addStretch()

        self.logo_icon = RoundedLogo(radius=12)
        self.logo_icon.setScaledContents(True)
        self.logo_icon.setFixedSize(60, 60)
        top_bar.addWidget(self.logo_icon, alignment=Qt.AlignmentFlag.AlignRight)

        self.content_layout.addLayout(top_bar)

        self.welcome_label = QLabel(f"WELCOME, ADMIN - {self.user_data['name']}")
        self.welcome_label.setFont(QFont("Arial", 18, QFont.Weight.Medium))
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setStyleSheet("""
            color: #4a3f7a;
            background-color: white;
            padding: 18px;
            border-radius: 10px;
            border: none;
        """)
        self.content_layout.addWidget(self.welcome_label)
        self.content_layout.addSpacing(15)

        self._build_user_cards()
        self._build_chart_section()

    def _build_user_cards(self):
        self.user_breakdown_frame = QFrame()
        ub_layout = QVBoxLayout(self.user_breakdown_frame)
        ub_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ub_layout.setSpacing(12)

        librarian_count = 0
        student_count = 0
        faculty_count = 0

        cards_row = QHBoxLayout()
        cards_row.setSpacing(18)
        cards_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.librarian_card = self.create_user_card("Librarians", librarian_count, "#1e88e5")
        self.student_card = self.create_user_card("Students", student_count, "#1e88e5")
        self.faculty_card = self.create_user_card("Faculties", faculty_count, "#1e88e5")

        cards_row.addWidget(self.librarian_card)
        cards_row.addWidget(self.student_card)
        cards_row.addWidget(self.faculty_card)

        ub_layout.addLayout(cards_row)
        self.content_layout.addWidget(self.user_breakdown_frame)

    def create_user_card(self, title, number, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {QColor(color).darker(115).name()});
                color: white;
                border-radius: 12px;
                border: none;
            }}
        """)

        shadow = self._create_card_shadow()
        card.setGraphicsEffect(shadow)

        card.setMinimumSize(290, 115)
        card.setMaximumSize(400, 135)

        try:
            card.setCursor(Qt.CursorShape.PointingHandCursor)
        except Exception:
            pass

        layout = QHBoxLayout(card)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Arial", 17, QFont.Weight.Bold))
        lbl_title.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(lbl_title)

        layout.addStretch()

        lbl_number = QLabel(str(number))
        lbl_number.setFont(QFont("Arial", 36, QFont.Weight.ExtraBold))
        lbl_number.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(lbl_number)

        card.number_label = lbl_number
        try:
            card.mousePressEvent = lambda event, t=title: self._emit_role(t)
        except Exception:
            pass
        return card

    def _emit_role(self, title_label: str):
        try:
            self.show_role_report.emit(title_label)
        except Exception:
            pass

    def set_get_users_callback(self, fn):
        try:
            self._get_users_callback = fn
        except Exception:
            self._get_users_callback = None

    def _on_user_list_changed(self):
        try:
            QTimer.singleShot(0, lambda: self._refresh_open_stat_report())
        except Exception:
            try:
                self._refresh_open_stat_report()
            except Exception:
                pass

    def _refresh_open_stat_report(self):
        try:
            if not self._open_report_dialog or not self._open_report_table or not self._open_report_role:
                return

            try:
                if not getattr(self._open_report_dialog, 'isVisible', lambda: False)():
                    self._open_report_dialog = None
                    self._open_report_table = None
                    self._open_report_role = None
                    self._open_report_title = None
                    return
            except Exception:
                pass

            if not self._get_users_callback:
                return

            try:
                users = self._get_users_callback(self._open_report_role) or []
            except Exception:
                users = []

            try:
                if self._open_report_title is not None:
                    self._open_report_title.setText(
                        f"Evidence / Report for: {self._open_report_role.title()} ({len(users)})"
                    )
            except Exception:
                pass

            try:
                table = self._open_report_table
                table.setRowCount(len(users))

                for r, u in enumerate(users):
                    def text(v):
                        try:
                            return str(v)
                        except Exception:
                            return ''

                    try:
                        table.setItem(r, 0, QTableWidgetItem(text(u.get('id') or u.get('user_id') or '')))
                        table.setItem(r, 1, QTableWidgetItem(text(u.get('name') or u.get('full_name') or '')))
                        table.setItem(r, 2, QTableWidgetItem(text(u.get('email') or '')))
                        table.setItem(r, 3, QTableWidgetItem(text(u.get('department') or u.get('role') or '')))
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception:
            pass

    def _create_card_shadow(self):
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(18)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 25))
        return shadow

    def _build_chart_section(self):
        chart_frame = QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e8e8f0;
            }
        """)

        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(25, 22, 25, 22)
        chart_layout.setSpacing(10)

        self.chart_widget = ChartWidget()
        self.chart_widget.setMinimumHeight(350)
        self.chart_widget.setMaximumHeight(450)
        chart_layout.addWidget(self.chart_widget)

        self._generate_chart()
        self.content_layout.addWidget(chart_frame)

    def _generate_chart(self):
        try:
            librarians = self._user_counts.get('librarians', 0) or 0
            students = self._user_counts.get('students', 0) or 0
            faculties = self._user_counts.get('faculties', 0) or 0
            self.chart_widget.set_data(librarians, students, faculties)
        except Exception as e:
            print(f"Error generating chart: {e}")

    def update_user_counts(self, librarians: int, students: int, faculties: int):
        self._user_counts.update({'librarians': librarians, 'students': students, 'faculties': faculties})
        try:
            self.librarian_card.number_label.setText(str(librarians))
            self.student_card.number_label.setText(str(students))
            self.faculty_card.number_label.setText(str(faculties))
        except Exception:
            pass

    def update_chart_data(self, librarians: int, students: int, faculties: int):
        self._user_counts.update({'librarians': librarians, 'students': students, 'faculties': faculties})
        try:
            self.chart_widget.set_data(librarians, students, faculties)
        except Exception:
            pass

    def update_chart(self):
        self._generate_chart()

    def add_page(self, widget):
        try:
            if self.stack.indexOf(widget) == -1:
                self.stack.addWidget(widget)
        except Exception:
            try:
                self.stack.addWidget(widget)
            except Exception:
                pass

    def set_current_page(self, widget):
        try:
            self.stack.setCurrentWidget(widget)
        except Exception:
            pass

    def show_stat_report(self, role: str, users: list):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Report — {role.title()}")
        dlg.setMinimumSize(700, 520)

        dlg_layout = QVBoxLayout(dlg)
        dlg_layout.setContentsMargins(12, 12, 12, 12)

        content = QFrame()
        content.setStyleSheet("QFrame { background: white; border-radius: 10px; }")
        dlg_layout.addWidget(content)

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(18, 18, 18, 18)
        content_layout.setSpacing(12)

        title = QLabel(f"Evidence / Report for: {role.title()} ({len(users or [])})")
        title.setFont(QFont("Poppins", 16))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #0b1226;")
        content_layout.addWidget(title)

        table = QTableWidget()
        table.setShowGrid(False)
        try:
            table.verticalHeader().setVisible(False)
        except Exception:
            pass
        try:
            table.setAlternatingRowColors(True)
        except Exception:
            pass

        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(['ID', 'Name', 'Email', 'Role'])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        filtered = users or []
        table.setRowCount(len(filtered))
        for r, u in enumerate(filtered):
            def text(v):
                try:
                    return str(v)
                except Exception:
                    return ''
            try:
                table.setItem(r, 0, QTableWidgetItem(text(u.get('id') or u.get('user_id') or '')))
                table.setItem(r, 1, QTableWidgetItem(text(u.get('name') or u.get('full_name') or '')))
                table.setItem(r, 2, QTableWidgetItem(text(u.get('email') or '')))
                table.setItem(r, 3, QTableWidgetItem(text(u.get('department') or u.get('role') or '')))
            except Exception:
                pass

        table.setMinimumHeight(160)
        content_layout.addWidget(table)

        try:
            self._open_report_dialog = dlg
            self._open_report_table = table
            self._open_report_role = (role or '').strip().lower()
            self._open_report_title = title 
        except Exception:
            pass

        btn_row = _QHBoxLayout()
        btn_row.addStretch()

        close_btn = QPushButton('Close')
        close_btn.setFixedWidth(96)
        close_btn.setStyleSheet(
            "QPushButton { padding:8px 12px; border-radius:6px; "
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1e88e5, stop:1 #1976d2); "
            "color:white; }"
        )
        close_btn.clicked.connect(dlg.accept)

        btn_row.addWidget(close_btn)
        content_layout.addLayout(btn_row)

        try:
            dlg.setModal(True)
            dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
        except Exception:
            pass

        try:
            dlg.finished.connect(lambda _: setattr(self, '_open_report_dialog', None))
        except Exception:
            pass

        dlg.exec()

    def show_detailed_error(self, title: str, message: str, detailed: str | None = None):
        try:
            from PyQt6.QtWidgets import QMessageBox
            msg = QMessageBox(self)
            msg.setWindowTitle(title)
            msg.setText(message)
            if detailed:
                try:
                    msg.setDetailedText(detailed)
                except Exception:
                    pass
            try:
                msg.setIcon(QMessageBox.Icon.Critical)
            except Exception:
                pass
            msg.exec()
        except Exception:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"{title}: {message}\n")
                    if detailed:
                        _f.write(detailed + "\n")
            except Exception:
                pass
