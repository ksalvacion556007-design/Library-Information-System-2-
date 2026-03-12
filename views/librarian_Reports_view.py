#librarian_Reports_view.py


import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHBoxLayout, QPushButton, QHeaderView, QFrame, QScrollArea,
    QComboBox, QFileDialog, QMessageBox
)
from PyQt6.QtGui import QFont, QColor, QTextDocument
from PyQt6.QtCore import Qt
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtGui import QPageSize
from PyQt6.QtCore import QMarginsF
from PyQt6.QtGui import QPageLayout

from views import style_table


class LibrarianReportsView(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(900, 650)
        self.setStyleSheet("background-color: #f7f7fc; font-family: Arial;")

        self._on_export_clicked = None
        self._on_prev_page_clicked = None
        self._on_next_page_clicked = None
        self._on_school_year_changed = None

        self._school_year_listeners = []
        self._prev_page_listeners = []
        self._next_page_listeners = []
        self._export_listeners = []

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        outer_layout.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)

        icon_lbl = QLabel("📊")
        icon_lbl.setFixedSize(56, 56)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet(
            "font-size:28pt; background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #e6f2ff, stop:1 #d0e9ff); border-radius:8px;"
        )
        header_layout.addWidget(icon_lbl, alignment=Qt.AlignmentFlag.AlignLeft)

        title_block = QVBoxLayout()
        title = QLabel("Library Inventory Report")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #2d2848;")
        title_block.addWidget(title)
        header_layout.addLayout(title_block)
        header_layout.addStretch()

        main_layout.addWidget(header_frame)

        dates_row = QHBoxLayout()
        dates_row.setSpacing(12)
        dates_row.addStretch()

        sy_lbl = QLabel("School Year:")
        sy_lbl.setFont(QFont("Arial", 11))
        dates_row.addWidget(sy_lbl)

        self.school_year_combo = QComboBox()
        self.school_year_combo.setEditable(False)
        self.school_year_combo.setFixedHeight(30)
        self.school_year_combo.setStyleSheet('''
            QComboBox { background-color: white; color: black; }
            QComboBox QAbstractItemView {
                background-color: white;
                color: black;
                selection-background-color: #1e88e5;
                selection-color: black;
            }
        ''')
        try:
            from datetime import datetime
            cur_year = datetime.now().year
            for y in range(cur_year + 1, cur_year - 8, -1):
                start = y - 1
                end = y
                self.school_year_combo.addItem(f"{start}\u2013{end}")
        except Exception:
            self.school_year_combo.addItem("2025\u20132026")

        # Default to 2025–2026 on first open (user can still change it)
        try:
            idx = self.school_year_combo.findText("2025\u20132026")
            if idx != -1:
                self.school_year_combo.setCurrentIndex(idx)
        except Exception:
            pass

        dates_row.addWidget(self.school_year_combo)
        dates_row.addStretch()
        main_layout.addLayout(dates_row)

        table_frame = QFrame()
        table_frame.setStyleSheet("background: white; border-radius: 10px; border:1px solid #e8e8f0;")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(20, 20, 20, 20)

        section_title = QLabel("Inventory Summary")
        section_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        section_title.setStyleSheet("color: #2d2848;")
        table_layout.addWidget(section_title)

        self.table = QTableWidget(4, 2)
        self.table.setHorizontalHeaderLabels(["Category", "Count"])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setAlternatingRowColors(True)

        self.table.setStyleSheet("""
            QTableWidget { background: white; border: none; font-size:12pt; alternate-background-color: #f7f9fc; }
            QHeaderView::section { background-color: #f3f4f6; color: #374151; padding: 12px; font-weight:700; border-bottom: 1px solid #e8e8f0; }
            QTableWidget::item { padding: 12px; border-bottom: 1px solid #e8e8f0; }
        """)

        try:
            style_table(self.table)
        except Exception:
            pass

        # ✅ remove blue highlight/focus when clicking cells (table 1)
        try:
            self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.table.setStyleSheet(self.table.styleSheet() + """
                QTableWidget::item:selected { background: transparent; color: inherit; }
                QTableWidget::item:focus { outline: none; }
            """)
        except Exception:
            pass

        header_h = self.table.horizontalHeader()
        header_h.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header_h.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        try:
            header_h.setStretchLastSection(True)
        except Exception:
            pass

        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setFixedHeight(52 + (4 * 52) + 20)
        for i in range(4):
            self.table.setRowHeight(i, 52)

        table_layout.addWidget(self.table)
        main_layout.addWidget(table_frame)

        # Transaction Log
        tx_frame = QFrame()
        tx_frame.setStyleSheet("background: white; border-radius: 10px; border:1px solid #e8e8f0;")
        tx_layout = QVBoxLayout(tx_frame)
        tx_layout.setContentsMargins(20, 20, 20, 20)
        tx_layout.setSpacing(12)

        tx_title = QLabel("Full Transaction Log")
        tx_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        tx_title.setStyleSheet("color: #2d2848;")
        tx_layout.addWidget(tx_title)

        self.transactions_table = QTableWidget(0, 6)
        self.transactions_table.setHorizontalHeaderLabels([
            "Date & Time", "Action Performed", "Performed By",
            "Affected Item", "Validation", "Status"
        ])
        self.transactions_table.verticalHeader().setVisible(False)
        self.transactions_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.transactions_table.setAlternatingRowColors(True)

        # ✅ remove highlight/focus when clicking cells (table 2)
        self.transactions_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        try:
            self.transactions_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        except Exception:
            pass

        try:
            style_table(self.transactions_table)
        except Exception:
            pass

        try:
            self.transactions_table.setStyleSheet(self.transactions_table.styleSheet() + """
                QTableWidget::item:selected { background: transparent; color: inherit; }
                QTableWidget::item:focus { outline: none; }
            """)
        except Exception:
            pass

        self.transactions_table.setWordWrap(True)
        header = self.transactions_table.horizontalHeader()
        for i in range(self.transactions_table.columnCount()):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        try:
            header.setStretchLastSection(True)
        except Exception:
            pass

        self.transactions_table.setFixedHeight(320)
        tx_layout.addWidget(self.transactions_table)

        pag_row = QHBoxLayout()
        pag_row.addStretch()

        self.prev_tx_btn = QPushButton("◀")
        self.prev_tx_btn.setFixedSize(36, 28)
        pag_row.addWidget(self.prev_tx_btn)

        self.tx_page_label = QLabel("Page 1 of 1")
        self.tx_page_label.setFont(QFont("Arial", 10))
        self.tx_page_label.setFixedWidth(140)
        self.tx_page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pag_row.addWidget(self.tx_page_label)

        self.next_tx_btn = QPushButton("▶")
        self.next_tx_btn.setFixedSize(36, 28)
        pag_row.addWidget(self.next_tx_btn)

        pag_row.addStretch()
        tx_layout.addLayout(pag_row)

        main_layout.addWidget(tx_frame)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.export_btn = QPushButton("📄 Export Report as PDF")
        self.export_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.export_btn.setFixedHeight(48)
        self.export_btn.setFixedWidth(300)
        self.export_btn.setStyleSheet(
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1e88e5, stop:1 #1976d2); "
            "color:white; border:none; border-radius:10px; padding: 8px 16px;"
        )
        btn_layout.addWidget(self.export_btn)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)
        main_layout.addStretch()

        self.export_btn.clicked.connect(self._handle_export_clicked)
        self.prev_tx_btn.clicked.connect(self._handle_prev_clicked)
        self.next_tx_btn.clicked.connect(self._handle_next_clicked)
        self.school_year_combo.currentIndexChanged.connect(self._handle_school_year_changed)

        self.set_data(0, 0, 0)
        self.set_transactions([])

    # ---------------- CALLBACK HANDLERS ----------------
    def _handle_export_clicked(self):
        try:
            if self._export_listeners:
                for cb in list(self._export_listeners):
                    try:
                        cb()
                    except Exception:
                        continue
                return
            if callable(self._on_export_clicked):
                self._on_export_clicked()
        except Exception:
            pass

    def _handle_prev_clicked(self):
        try:
            if self._prev_page_listeners:
                for cb in list(self._prev_page_listeners):
                    try:
                        cb()
                    except Exception:
                        continue
                return
            if callable(self._on_prev_page_clicked):
                self._on_prev_page_clicked()
        except Exception:
            pass

    def _handle_next_clicked(self):
        try:
            if self._next_page_listeners:
                for cb in list(self._next_page_listeners):
                    try:
                        cb()
                    except Exception:
                        continue
                return
            if callable(self._on_next_page_clicked):
                self._on_next_page_clicked()
        except Exception:
            pass

    def _handle_school_year_changed(self):
        try:
            if self._school_year_listeners:
                for cb in list(self._school_year_listeners):
                    try:
                        cb()
                    except Exception:
                        continue
                return
            if callable(self._on_school_year_changed):
                self._on_school_year_changed()
        except Exception:
            pass

    def add_school_year_listener(self, callback):
        try:
            if callable(callback):
                self._school_year_listeners.append(callback)
        except Exception:
            pass

    def add_prev_page_listener(self, callback):
        try:
            if callable(callback):
                self._prev_page_listeners.append(callback)
        except Exception:
            pass

    def add_next_page_listener(self, callback):
        try:
            if callable(callback):
                self._next_page_listeners.append(callback)
        except Exception:
            pass

    def add_export_listener(self, callback):
        try:
            if callable(callback):
                self._export_listeners.append(callback)
        except Exception:
            pass

    # ---------------- SUMMARY ----------------
    def set_data(self, available: int, borrowed: int, returned: int):
        # Total inventory copies = currently available copies + currently borrowed copies
        total = (available or 0) + (borrowed or 0)
        rows = [
            ("Available Books", str(available)),
            ("Borrowed Books", str(borrowed)),
            ("Returned Books", str(returned)),
            ("Total", str(total)),
        ]
        self.table.setRowCount(len(rows))
        for i, (k, v) in enumerate(rows):
            key_item = QTableWidgetItem(k)
            key_item.setFont(QFont("Arial", 12))
            key_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            key_item.setFlags(Qt.ItemFlag.ItemIsEnabled)

            val_item = QTableWidgetItem(v)
            if i == len(rows) - 1:
                val_item.setFont(QFont("Arial", 13, QFont.Weight.Bold))
                val_item.setForeground(QColor("black"))
            else:
                val_item.setFont(QFont("Arial", 13))
            val_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            val_item.setFlags(Qt.ItemFlag.ItemIsEnabled)

            self.table.setItem(i, 0, key_item)
            self.table.setItem(i, 1, val_item)

    # ---------------- TRANSACTIONS TABLE ----------------
    def set_transactions(self, transactions: list):
        tx = list(transactions or [])

        try:
            self.transactions_table.setSortingEnabled(False)
        except Exception:
            pass

        try:
            self.transactions_table.clearSpans()
        except Exception:
            pass

        self.transactions_table.clearContents()
        self.transactions_table.setRowCount(0)

        header = self.transactions_table.horizontalHeader()

        if not tx:
            try:
                for i in range(self.transactions_table.columnCount()):
                    header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
                header.setStretchLastSection(True)
            except Exception:
                pass

            self.transactions_table.setRowCount(1)
            placeholder = QTableWidgetItem("No transactions found")
            placeholder.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            placeholder.setFont(QFont("Arial", 12, QFont.Weight.DemiBold))
            placeholder.setFlags(Qt.ItemFlag.ItemIsEnabled)

            self.transactions_table.setItem(0, 0, placeholder)
            self.transactions_table.setSpan(0, 0, 1, self.transactions_table.columnCount())
            self.transactions_table.setRowHeight(0, 60)
            return

        try:
            for i in range(self.transactions_table.columnCount()):
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
            header.setStretchLastSection(True)
        except Exception:
            pass

        self.transactions_table.setRowCount(len(tx))
        for r, item in enumerate(tx):
            def _get(*keys):
                for k in keys:
                    try:
                        v = item.get(k)
                        if v is not None:
                            return str(v)
                    except Exception:
                        continue
                return ""

            dt = _get("datetime", "transaction_datetime")
            act = _get("action_performed", "action_type")
            perf = _get("performed_by")
            aff = _get("affected_account", "target_label")
            val = _get("validation", "remarks")
            stat = _get("status_label", "status_raw")

            values = [dt, act, perf, aff, val, stat]
            for c, text in enumerate(values):
                cell = QTableWidgetItem(text)
                cell.setFlags(Qt.ItemFlag.ItemIsEnabled)
                cell.setToolTip(text)

                if c == 5:
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                    if stat.strip().lower() == "success":
                        cell.setForeground(QColor("#1e7e34"))
                    else:
                        cell.setForeground(QColor("#b02a37"))
                else:
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

                self.transactions_table.setItem(r, c, cell)

        try:
            self.transactions_table.resizeRowsToContents()
        except Exception:
            pass
        # Ensure the transactions view starts scrolled to the top
        try:
            self.transactions_table.scrollToTop()
        except Exception:
            try:
                self.transactions_table.verticalScrollBar().setValue(0)
            except Exception:
                pass
        try:
            vs = getattr(self.transactions_table, 'verticalScrollBar', None)
            if callable(vs):
                try:
                    vs().setValue(0)
                except Exception:
                    pass
        except Exception:
            pass

    def set_tx_pagination(self, page: int, total_pages: int):
        try:
            page = int(page or 1)
            total_pages = int(total_pages or 1)
            self.tx_page_label.setText(f"Page {page} of {total_pages}")
            self.prev_tx_btn.setEnabled(page > 1)
            self.next_tx_btn.setEnabled(page < total_pages)
        except Exception:
            self.tx_page_label.setText("Page 1 of 1")

    REPORT_HTML_TEMPLATE = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset='UTF-8'/>
    <style>
        body {{ font-family: Arial, Helvetica, sans-serif; color: #222; background: white; padding: 28px; }}
        .header {{ text-align: center; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 3px solid #1e88e5; }}
        h1 {{ font-size: 40pt; color: #1e88e5; margin: 0; font-weight: 900; letter-spacing: 6px; }}
        h2 {{ font-size: 22pt; color: #333; margin: 8px 0 6px 0; font-weight: 800; }}
        .meta {{ color: #666; font-size: 12pt; font-style: italic; margin-top: 4px; }}

        table {{ border-collapse: collapse; }}
        th {{ background: #1e88e5; color: white; padding: 10px; text-align: left; }}
        td {{ padding: 10px; border-bottom: 1px solid #e0e0e0; vertical-align: top; font-size: 11pt; }}

        .footer {{ margin-top: 18px; text-align: center; color: #888; font-size: 10pt; padding-top: 10px; border-top: 1px solid #ddd; }}
        .section {{ margin-top: 18px; }}
        .status-ok {{ color: #1e7e34; font-weight: 700; }}
        .status-bad {{ color: #b02a37; font-weight: 700; }}

        .summary-page {{
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 60vh; /* center the summary vertically on the first page */
            padding: 20px 0;
            box-sizing: border-box;
        }}
        .summary-table {{
            width: 360px;
            max-width: 70%;
            margin: 0 auto;
        }}
        .summary-table table {{
            width: 100%;
        }}

        /* ✅ Put transactions on the next page */
        .transactions-section {{ page-break-before: always; break-before: page; }}
        .transactions-section table {{ width: 100%; margin-top: 12px; }}
    </style>
    </head>
    <body>
        <div class='header'>
            <h1>BOOKTRACK SYSTEM</h1>
            <h2>Library Inventory Report</h2>
            <div class='meta'>Generated on: {generated_text}</div>
            {prepared_block}
            {school_year_block}
        </div>

        <div class='section summary-page'>
            <div class='summary-table'>
                <table>
                    <thead>
                        <tr><th>Metric</th><th>Count</th></tr>
                    </thead>
                    <tbody>
                        <tr><td>Available Books</td><td>{available}</td></tr>
                        <tr><td>Borrowed Books</td><td>{borrowed}</td></tr>
                        <tr><td>Returned Books</td><td>{returned}</td></tr>
                        <tr><td><b>Total</b></td><td><b>{total}</b></td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div class='section transactions-section'>
            <h3>Full Transaction Log</h3>
            {transactions_html}
        </div>

        <div class='footer'>
            <p>This report is automatically generated by BookTrack System</p>
        </div>
    </body>
    </html>
    """

    def _build_transactions_html(self, transactions: list) -> str:
        try:
            if not transactions:
                return "<div class='meta'>No transactions found.</div>"

            rows = []
            for r in (transactions or [])[:500]:
                dt_str = str(r.get('datetime') or '')
                action_performed = str(r.get('action_performed') or '')
                performed_by = str(r.get('performed_by') or '')
                affected = str(r.get('affected_account') or '')
                validation = str(r.get('validation') or '')
                status_raw = str(r.get('status_raw') or r.get('status') or '')
                ok = str(status_raw).strip().lower() in ('success', 'ok', 'completed', 'true', '1')
                status_html = "<span class='status-ok'>Success</span>" if ok else "<span class='status-bad'>Failed</span>"

                rows.append(
                    f"<tr>"
                    f"<td>{dt_str}</td>"
                    f"<td>{action_performed}</td>"
                    f"<td>{performed_by}</td>"
                    f"<td>{affected}</td>"
                    f"<td>{validation}</td>"
                    f"<td style='text-align:center;'>{status_html}</td>"
                    f"</tr>"
                )

            head = (
                "<table>"
                "<thead><tr>"
                "<th>Date &amp; Time</th>"
                "<th>Action Performed</th>"
                "<th>Performed By</th>"
                "<th>Affected Item</th>"
                "<th>Validation</th>"
                "<th style='text-align:center;'>Status</th>"
                "</tr></thead><tbody>"
            )
            return head + "".join(rows) + "</tbody></table>"
        except Exception:
            return "<div class='meta'>Unable to build transaction log.</div>"

    def render_report_html(self, generated_text, date_range_text, available, borrowed, returned, total, prepared_by='', transactions=None):
        try:
            pb = (prepared_by or '').strip()
            prepared_block = f"<div class='meta'>Prepared by: {pb if pb else 'Librarian'}</div>"

            sy = ""
            try:
                sy = str(self.school_year_combo.currentText() or "").strip()
            except Exception:
                sy = ""
            school_year_block = f"<div class='meta'>School Year: {sy}</div>" if sy else ""

            tx_html = self._build_transactions_html(transactions or [])

            return self.REPORT_HTML_TEMPLATE.format(
                generated_text=generated_text,
                prepared_block=prepared_block,
                school_year_block=school_year_block,
                available=available,
                borrowed=borrowed,
                returned=returned,
                total=total,
                transactions_html=tx_html,
            )
        except Exception:
            return (
                "<html><body style='font-family:Arial;'>"
                "<h2>BOOKTRACK SYSTEM</h2>"
                "<p>Report could not be rendered.</p>"
                "</body></html>"
            )

    def export_report_pdf_file(self, generated_text, date_range_text, available, borrowed, returned, total, prepared_by='', transactions=None):
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Save Inventory Report",
                "librarian_inventory_report.pdf",
                "PDF Files (*.pdf)"
            )
            if not filename:
                return False
            if not str(filename).lower().endswith(".pdf"):
                filename = f"{filename}.pdf"

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            printer.setPageOrientation(QPageLayout.Orientation.Landscape)
            printer.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter)
            printer.setResolution(300)

            html = self.render_report_html(
                generated_text, date_range_text,
                available, borrowed, returned,
                (available or 0) + (borrowed or 0),
                prepared_by,
                transactions=transactions
            )

            if not str(html or "").strip():
                self.show_warning(
                    "Export Report",
                    "Nothing to print (report HTML is empty). Export was cancelled or failed to create the PDF."
                )
                return False

            doc = QTextDocument()
            doc.setDefaultFont(QFont("Arial", 11))

            try:
                from PyQt6.QtCore import QSizeF
                rect = printer.pageRect(QPrinter.Unit.Point)
                doc.setPageSize(QSizeF(rect.width(), rect.height()))
            except Exception:
                pass

            doc.setHtml(html)
            doc.print(printer)

            if os.path.exists(filename):
                self.show_information("Export Complete", f"Report exported successfully to:\n{filename}")
            else:
                self.show_warning("Export Report", f"Export finished but file not found:\n{filename}")

            return True
        except Exception:
            self.show_critical("Export Failed", "Failed to generate report.")
            return False

    def show_critical(self, title, message):
        QMessageBox.critical(self, title, message)

    def show_warning(self, title, message):
        QMessageBox.warning(self, title, message)

    def show_information(self, title, message):
        QMessageBox.information(self, title, message)
