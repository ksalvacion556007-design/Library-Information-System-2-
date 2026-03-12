#librarian_dashboard_view.py

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QToolButton
from PyQt6.QtGui import QPixmap, QFont, QPainter, QPainterPath
from views.chart_widget import ChartWidget
from PyQt6.QtCore import Qt


# ================================================================
# CUSTOM WIDGET: Rounded Icon (Profile Picture)
# ================================================================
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


# (Removed RoundedLogo - reuse RoundedIcon for small logo instances)


# ================================================================
# MAIN VIEW: LibrarianDashboardView
# ================================================================
class LibrarianDashboardView(QWidget):
    def __init__(self, user_data: dict):
        super().__init__()
        self.user_data = user_data
        self.setStyleSheet("background-color: #f0f4f8; font-family: Poppins, Arial;")

        # ============================================================
        # OUTER LAYOUT: sidebar + stacked content
        # ============================================================
        from PyQt6.QtWidgets import QStackedWidget, QWidget
        self.outer_layout = QHBoxLayout(self)
        self.outer_layout.setContentsMargins(0, 0, 0, 0)
        self.outer_layout.setSpacing(0)

        # right-side container holds the dashboard page content
        self.right_container = QWidget()
        self.main_layout = QVBoxLayout(self.right_container)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # build the main content into the right container
        self._build_main_content()

        # stacked widget to host dashboard and other pages
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.right_container)
        self.outer_layout.addWidget(self.stacked_widget, stretch=1)

    def add_page(self, widget):
        try:
            self.stacked_widget.addWidget(widget)
        except Exception:
            pass

    def set_current_page(self, widget):
        try:
            self.stacked_widget.setCurrentWidget(widget)
        except Exception:
            pass

    # --------------------------
    # Sidebar + UI move-ins
    # --------------------------
    def build_sidebar(self):
        """Construct sidebar UI and attach it to the view's outer layout."""
        from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton
        # create sidebar similar to previous controller implementation
        sidebar = QWidget()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("background-color: #e0e5ef;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 20, 20, 20)
        sidebar_layout.setSpacing(15)

        # profile icon
        self.profile_icon = RoundedIcon(radius=12)
        try:
            self.profile_icon.setPixmap(QPixmap("Picture1.png"))
            self.profile_icon.setScaledContents(True)
        except Exception:
            pass
        self.profile_icon.setFixedSize(50, 50)
        sidebar_layout.addWidget(self.profile_icon, alignment=Qt.AlignmentFlag.AlignHCenter)

        # name & email labels (controller will populate text)
        self.sidebar_name_label = QLabel(self.user_data.get("name", "Librarian Name"))
        self.sidebar_name_label.setFont(QFont("Poppins", 11))
        self.sidebar_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.sidebar_name_label)

        self.sidebar_email_label = QLabel(self.user_data.get("email", "librarian@example.com"))
        self.sidebar_email_label.setFont(QFont("Poppins", 9))
        self.sidebar_email_label.setStyleSheet("color: gray;")
        self.sidebar_email_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(self.sidebar_email_label)

        sidebar_layout.addSpacing(30)

        # menu buttons
        self.dashboard_btn = QPushButton("Dashboard")
        self.manage_book_classifications_btn = QPushButton("Book Classifications")
        self.manage_books_btn = QPushButton("Manage Books")
        self.borrowing_records_btn = QPushButton("Borrowing Records")
        self.reports_btn = QPushButton("Reports")
        self.archive_btn = QPushButton("Archive")
        self.logout_btn = QPushButton("Logout")

        self.menu_buttons = [
            self.dashboard_btn,
            self.manage_book_classifications_btn,
            self.manage_books_btn,
            self.borrowing_records_btn,
            self.reports_btn,
            self.archive_btn,
            self.logout_btn,
        ]

        for btn in self.menu_buttons:
            btn.setFont(QFont("Poppins", 10))
            btn.setFixedHeight(44)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e0e5ef;
                    color: #000;
                    border: none;
                    border-radius: 8px;
                    text-align: left;
                    padding-left: 15px;
                }
                QPushButton:hover { background-color: #c0c9e0; }
            """)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        # attach sidebar to this view's outer layout (left side)
        try:
            self.outer_layout.insertWidget(0, sidebar)
        except Exception:
            pass

        # expose sidebar on view
        self.sidebar = sidebar

    def connect_sidebar_buttons(self, controller):
        """Hook sidebar button signals to controller methods."""
        try:
            self.dashboard_btn.clicked.connect(controller.show_dashboard)
        except Exception:
            pass
        try:
            self.manage_book_classifications_btn.clicked.connect(controller.show_book_classifications)
        except Exception:
            pass
        try:
            self.manage_books_btn.clicked.connect(controller.show_manage_books)
        except Exception:
            pass
        try:
            self.borrowing_records_btn.clicked.connect(controller.show_borrowing_records)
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

    def show_stat_report(self, role: str):
        """Open the stat/report dialog. This UI previously lived in controller."""
        try:
            # mirror previous implementation; bring UI code into view
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QHBoxLayout, QFrame, QLabel, QPushButton
            from PyQt6.QtGui import QFont
            from PyQt6.QtCore import Qt

            dlg = QDialog(self)
            dlg.setWindowTitle(f"Report — {role.title()}")
            dlg.setMinimumSize(780, 520)

            dlg_layout = QVBoxLayout(dlg)
            dlg_layout.setContentsMargins(12, 12, 12, 12)

            content = QFrame()
            content.setStyleSheet("QFrame { background: white; border-radius: 10px; }")
            dlg_layout.addWidget(content)

            content_layout = QVBoxLayout(content)
            content_layout.setContentsMargins(18, 18, 18, 18)
            content_layout.setSpacing(12)

            title = QLabel(f"Evidence / Report for: {role.title()}")
            title.setFont(QFont("Poppins", 16))
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet("color: #0b1226;")
            content_layout.addWidget(title)

            from PyQt6.QtWidgets import QSizePolicy
            table = QTableWidget()
            try:
                table.setShowGrid(False)
            except Exception:
                pass
            try:
                table.verticalHeader().setVisible(False)
            except Exception:
                pass
            try:
                table.setAlternatingRowColors(True)
            except Exception:
                pass

            def date_only(v):
                try:
                    s = str(v or '')
                    if 'T' in s:
                        s = s.split('T', 1)[0]
                    elif ' ' in s:
                        s = s.split(' ', 1)[0]
                    return s[:10]
                except Exception:
                    return ''

            # create minimal model access like prior controller
            try:
                from models.librarian_book_model import LibrarianBookModel
                from models.librarian_borrowing_model import LibrarianBorrowingModel
                book_model = LibrarianBookModel()
                borrowing_model = LibrarianBorrowingModel()
            except Exception:
                book_model = None
                borrowing_model = None

            if role.lower() in ('available', 'borrowed', 'returned'):
                if role.lower() == 'available':
                    rows = []
                    try:
                        if borrowing_model:
                            rows = borrowing_model.get_available_books()
                        elif book_model:
                            rows = book_model.get_available_books()
                        else:
                            rows = []
                    except Exception:
                        rows = []
                    # Aggregate books by title+author to avoid redundant rows.
                    # Show one row per unique book with correct `Quantity` equal to available copies.
                    aggregated = {}
                    try:
                        for b in (rows or []):
                            try:
                                key = (str(b.get('title') or '').strip(), str(b.get('author') or '').strip())
                            except Exception:
                                key = (str(b.get('title') or '').strip(), '')
                            try:
                                qty = int(b.get('quantity') or 0)
                            except Exception:
                                qty = 0
                            if key in aggregated:
                                aggregated[key]['quantity'] = aggregated[key].get('quantity', 0) + qty
                            else:
                                aggregated[key] = {
                                    'book_id': b.get('book_id') or b.get('id'),
                                    'title': b.get('title') or '',
                                    'author': b.get('author') or '',
                                    'quantity': qty,
                                }
                    except Exception:
                        # fallback: show raw rows if aggregation fails
                        aggregated = { (str(b.get('title') or '').strip(), str(b.get('author') or '').strip()): {
                            'book_id': b.get('book_id') or b.get('id'), 'title': b.get('title'), 'author': b.get('author'), 'quantity': int(b.get('quantity') or 0)
                        } for b in (rows or []) }

                    display_rows = list(aggregated.values())

                    table.setColumnCount(4)
                    table.setHorizontalHeaderLabels(['Book ID', 'Title', 'Author', 'Quantity'])
                    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                    table.setRowCount(len(display_rows))
                    for r, b in enumerate(display_rows):
                        def text(v):
                            try:
                                return str(v)
                            except Exception:
                                return ''
                        table.setItem(r, 0, QTableWidgetItem(text(b.get('book_id') or b.get('id') or '')))
                        table.setItem(r, 1, QTableWidgetItem(text(b.get('title') or '')))
                        table.setItem(r, 2, QTableWidgetItem(text(b.get('author') or '')))
                        table.setItem(r, 3, QTableWidgetItem(text(b.get('quantity') or 0)))

                elif role.lower() == 'borrowed':
                    rows = []
                    try:
                        rows = borrowing_model.get_active_borrowed_records() if borrowing_model else []
                    except Exception:
                        rows = []
                    table.setColumnCount(5)
                    table.setHorizontalHeaderLabels(['Record ID', 'Book', 'Borrower', 'Borrow Date', 'Due Date'])
                    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                    table.setRowCount(len(rows))
                    for r, rec in enumerate(rows):
                        def text(v):
                            try:
                                return str(v)
                            except Exception:
                                return ''
                        table.setItem(r, 0, QTableWidgetItem(text(rec.get('record_id') or '')))
                        table.setItem(r, 1, QTableWidgetItem(text(rec.get('title') or '')))
                        table.setItem(r, 2, QTableWidgetItem(text(rec.get('name') or rec.get('id_display') or '')))
                        table.setItem(r, 3, QTableWidgetItem(date_only(rec.get('borrow_date') or '')))
                        table.setItem(r, 4, QTableWidgetItem(date_only(rec.get('due_date') or '')))

                else:
                    rows = []
                    try:
                        rows = borrowing_model.get_all_borrow_records() if borrowing_model else []
                        rows = [r for r in (rows or []) if (r.get('status') or '').lower() == 'returned']
                    except Exception:
                        rows = []
                    table.setColumnCount(5)
                    table.setHorizontalHeaderLabels(['Record ID', 'Book', 'Borrower', 'Return Date', 'Status'])
                    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                    table.setRowCount(len(rows))
                    for r, rec in enumerate(rows):
                        def text(v):
                            try:
                                return str(v)
                            except Exception:
                                return ''
                        table.setItem(r, 0, QTableWidgetItem(text(rec.get('record_id') or '')))
                        table.setItem(r, 1, QTableWidgetItem(text(rec.get('title') or '')))
                        table.setItem(r, 2, QTableWidgetItem(text(rec.get('name') or rec.get('id_display') or '')))
                        table.setItem(r, 3, QTableWidgetItem(date_only(rec.get('return_date') or '')))
                        table.setItem(r, 4, QTableWidgetItem(text(rec.get('status') or '')))
            else:
                table.setColumnCount(4)
                table.setHorizontalHeaderLabels(['ID', 'Name', 'Email', 'Role'])
                table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                try:
                    from models.user_model import UserModel
                    users = UserModel().get_all_users() or []
                    filtered = [u for u in users if (str(u.get('role') or u.get('type') or '')).lower() == role.lower()]
                    table.setRowCount(len(filtered))
                    for r, u in enumerate(filtered):
                        def text(v):
                            try:
                                return str(v)
                            except Exception:
                                return ''
                        table.setItem(r, 0, QTableWidgetItem(text(u.get('id') or u.get('user_id') or '')))
                        table.setItem(r, 1, QTableWidgetItem(text(u.get('name') or u.get('full_name') or '')))
                        table.setItem(r, 2, QTableWidgetItem(text(u.get('email') or '')))
                        table.setItem(r, 3, QTableWidgetItem(text(u.get('department') or u.get('role') or '')))
                except Exception:
                    table.setRowCount(0)

            try:
                table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            except Exception:
                pass
            # Add table with stretch so it expands to fill available dialog height
            content_layout.addWidget(table, 1)

            btn_row = QHBoxLayout()
            btn_row.addStretch()
            close_btn = QPushButton('Close')
            try:
                close_btn.setFixedWidth(96)
                close_btn.setStyleSheet("QPushButton { padding:8px 12px; border-radius:6px; background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1e88e5, stop:1 #1976d2); color:white; }")
            except Exception:
                pass
            close_btn.clicked.connect(dlg.accept)
            btn_row.addWidget(close_btn)
            content_layout.addLayout(btn_row)

            try:
                dlg.setModal(True)
                dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
            except Exception:
                pass
            dlg.exec()
        except Exception:
            pass

    def export_dashboard_pdf(self):
        """Export dashboard UI to PDF (moved from controller)."""
        try:
            from PyQt6.QtWidgets import QFileDialog, QMessageBox
            from PyQt6.QtGui import QPdfWriter, QPainter
            filename, _ = QFileDialog.getSaveFileName(self, "Save Dashboard PDF", "librarian_dashboard.pdf", "PDF Files (*.pdf)")
            if not filename:
                return
            pdf = QPdfWriter(filename)
            painter = QPainter(pdf)
            # render main content area
            try:
                self.content.render(painter)
            except Exception:
                pass
            painter.end()
            QMessageBox.information(self, "Export Complete", f"Dashboard exported to {filename}")
        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Export Failed", str(e))

    def print_user_statistics_report(self):
        """Print or save a user statistics report (moved from controller)."""
        try:
            from PyQt6.QtWidgets import QFileDialog, QMessageBox
            from PyQt6.QtGui import QTextDocument
            from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

            from models.user_model import UserModel
            librarians = UserModel().get_user_count('librarian')
            students = UserModel().get_user_count('student')
            faculties = UserModel().get_user_count('faculty')
            grand_total = (librarians or 0) + (students or 0) + (faculties or 0)

            html = f"""
            <html><body>
            <h2>User Statistics Report</h2>
            <table border='1' cellpadding='6' cellspacing='0'>
            <tr><th>Category</th><th>Count</th></tr>
            <tr><td>Total Librarians</td><td>{librarians}</td></tr>
            <tr><td>Total Students</td><td>{students}</td></tr>
            <tr><td>Total Faculty</td><td>{faculties}</td></tr>
            <tr><th>Grand Total Users</th><th>{grand_total}</th></tr>
            </table>
            </body></html>
            """

            doc = QTextDocument()
            doc.setHtml(html)

            printer = QPrinter()
            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle("Print User Statistics Report")
            if dialog.exec() == QPrintDialog.DialogCode.Accepted:
                doc.print(printer)
                QMessageBox.information(self, "Print", "Report sent to printer or saved as PDF.")
            else:
                save_file, _ = QFileDialog.getSaveFileName(self, "Save Report as PDF", "user_statistics_report.pdf", "PDF Files (*.pdf)")
                if save_file:
                    pdf_printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                    pdf_printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                    pdf_printer.setOutputFileName(save_file)
                    doc.print(pdf_printer)
                    QMessageBox.information(self, "Saved", f"Report saved to {save_file}")

        except Exception as e:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Report Error", str(e))

    # ================================================================
    # MAIN CONTENT BUILD
    # ================================================================
    def _build_main_content(self):
        # Main white content area (rounded panel like admin)
        self.content = QFrame()
        self.content.setStyleSheet("background: white; border-radius: 12px; border: 1px solid #e8e8f0;")
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(36, 28, 36, 28)
        content_layout.setSpacing(20)

        # Top Bar
        top_bar = QHBoxLayout()
        # center the dashboard title by adding stretchers on both sides
        top_bar.addStretch()
        self.dashboard_title = QLabel("DASHBOARD")
        from views import style_header
        style_header(self.dashboard_title, color="#1e88e5", font_family="Poppins", size=50)
        self.dashboard_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(self.dashboard_title)
        top_bar.addStretch()
        content_layout.addLayout(top_bar)

        # Welcome Label
        self.welcome_label = QLabel(f"WELCOME, LIBRARIAN - {self.user_data.get('name', 'User')}")
        self.welcome_label.setFont(QFont("Poppins", 20, QFont.Weight.Medium))
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setStyleSheet("""
            color: #0056b3;
            background-color: white;
            padding: 16px;
            border-radius: 12px;
            border: 1px solid rgba(0, 86, 179, 0.1);
        """)
        content_layout.addWidget(self.welcome_label)
        content_layout.addSpacing(28)

        # Book Statistics Cards (single row of three cards)
        self._build_book_cards(content_layout)

        # Chart panel
        chart_frame = QFrame()
        chart_frame.setStyleSheet("background: white; border-radius: 10px; border: 1px solid #e8e8f0;")
        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(20, 18, 20, 18)
        chart_title = QLabel("Book Distribution")
        chart_title.setFont(QFont("Poppins", 16, QFont.Weight.Bold))
        chart_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chart_layout.addWidget(chart_title)
        try:
            self.chart_widget = ChartWidget()
            # give chart a reasonable height so it's fully visible
            try:
                self.chart_widget.setMinimumHeight(260)
            except Exception:
                pass
            chart_layout.addWidget(self.chart_widget)
        except Exception:
            self.chart_widget = None
        content_layout.addWidget(chart_frame)

        content_layout.addStretch()
        self.main_layout.addWidget(self.content)

    # ================================================================
    # BOOK CARDS BUILD
    # ================================================================
    def _build_book_cards(self, parent_layout):
        self.book_stats_frame = QFrame()
        bs_layout = QVBoxLayout(self.book_stats_frame)
        bs_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bs_layout.setSpacing(12)

        # Create cards with placeholder zeros (controller will update with real-time data)
        # Use the same blue style for the three cards to match admin look
        # Cards represent book metrics for librarians: Available, Borrowed, Returned
        self.available_card = self.create_book_card("Available Books", 0, "#1976d2")
        self.borrowed_card = self.create_book_card("Borrowed Books", 0, "#1e88e5")
        self.returned_card = self.create_book_card("Returned Books", 0, "#2196f3")

        # Single row with three equally spaced cards
        row = QHBoxLayout()
        row.setSpacing(26)
        row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(self.available_card)
        row.addWidget(self.borrowed_card)
        row.addWidget(self.returned_card)
        bs_layout.addLayout(row)

        parent_layout.addWidget(self.book_stats_frame)

    # ================================================================
    # CREATE BOOK CARD METHOD
    # ================================================================
    def create_book_card(self, title, number, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {self._darken_color(color)});
                color: white;
                border-radius: 16px;
                border: none;
            }}
        """)

        # Add shadow effect
        shadow = self._create_card_shadow()
        card.setGraphicsEffect(shadow)

        card.setMinimumSize(320, 120)
        card.setMaximumSize(440, 140)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        lbl_title = QLabel(title)
        lbl_title.setObjectName("title_label")  # Mark as title to skip during updates
        lbl_title.setFont(QFont("Poppins", 18, QFont.Weight.Bold))
        lbl_title.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(lbl_title)
        layout.addStretch()

        lbl_number = QLabel(str(number))
        lbl_number.setObjectName("number_label")  # Mark as number label for easy updates
        lbl_number.setFont(QFont("Poppins", 46, QFont.Weight.ExtraBold))
        lbl_number.setStyleSheet("color: white; background: transparent;")
        layout.addWidget(lbl_number)
        return card

    def _darken_color(self, color):
        """Helper to create gradient effect"""
        color_map = {
            "#059669": "#047857",
            "#0d6efd": "#0a58ca",
            "#dc3545": "#b02a37",
            "#f59e0b": "#d97706"
        }
        return color_map.get(color, color)

    def _create_card_shadow(self):
        """Create shadow for cards"""
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        from PyQt6.QtGui import QColor
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 30))
        return shadow

    def update_stats(self, available: int, borrowed: int, returned: int, *, librarians: int = 0, students: int = 0, faculties: int = 0):
        """Update the dashboard UI (card numbers and chart) from controller-provided metrics.

        This centralizes all direct widget manipulation in the view.
        """
        try:
            try:
                avail_lbl = self.available_card.findChild(QLabel, 'number_label')
                if avail_lbl is not None:
                    avail_lbl.setText(str(available))
            except Exception:
                pass

            try:
                borrowed_lbl = self.borrowed_card.findChild(QLabel, 'number_label')
                if borrowed_lbl is not None:
                    borrowed_lbl.setText(str(borrowed))
            except Exception:
                pass

            try:
                returned_lbl = self.returned_card.findChild(QLabel, 'number_label')
                if returned_lbl is not None:
                    returned_lbl.setText(str(returned))
            except Exception:
                pass

            # update chart if available
            try:
                chart = getattr(self, 'chart_widget', None)
                if chart:
                    try:
                        chart.set_data(available, borrowed, returned,
                                       labels=['Available Books', 'Borrowed Books', 'Returned Books'])
                    except Exception:
                        try:
                            chart.set_data(available, borrowed, returned)
                        except Exception:
                            pass
            except Exception:
                pass
        except Exception:
            pass

    def highlight_menu_button(self, active_button):
        """Highlight the active sidebar button and reset others.

        The view keeps track of the current active button in `self._active_button`.
        """
        try:
            self._active_button = active_button
        except Exception:
            pass
        except Exception:
            pass

    def schedule_sync(self, callback, delay_ms: int = 0):
        """Schedule a callback on the Qt main thread after `delay_ms` milliseconds.
        Controllers should call this helper instead of importing QTimer.
        """
        try:
            from PyQt6.QtCore import QTimer
            try:
                QTimer.singleShot(int(delay_ms) if delay_ms else 0, callback)
            except Exception:
                try:
                    callback()
                except Exception:
                    pass
        except Exception:
            try:
                callback()
            except Exception:
                pass

    def install_card_handlers(self, callback):
        try:
            mapping = {
                'available_card': 'available',
                'borrowed_card': 'borrowed',
                'returned_card': 'returned',
            }
            for attr, role in mapping.items():
                try:
                    card = getattr(self, attr, None)
                    if card is None:
                        continue
                    def _mk(ev, _role=role):
                        try:
                            callback(_role)
                        except Exception:
                            pass
                    try:
                        card.mousePressEvent = lambda ev, _cb=_mk: _cb(ev)
                    except Exception:
                        pass
                except Exception:
                    pass
        except Exception:
            pass