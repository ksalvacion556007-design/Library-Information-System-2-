#admin_reports_view.py

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHBoxLayout, QSizePolicy, QHeaderView, QFrame, QPushButton,
    QScrollArea, QComboBox, QFileDialog
)
from PyQt6.QtGui import QFont, QColor, QTextDocument
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtGui import QPageSize, QPageLayout
from PyQt6.QtCore import QMarginsF
from pathlib import Path
from PyQt6.QtCore import Qt
from datetime import datetime
import os

from views import style_table
from views import style_header


class AdminReportsView(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(900, 650)
        self.setStyleSheet("background-color: #f7f7fc; font-family: Arial;")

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
        header_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #e8e8f0;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(30, 25, 30, 25)
        header_layout.setSpacing(10)

        title_row = QHBoxLayout()
        title_row.setSpacing(15)

        icon_label = QLabel("📊")
        icon_label.setFont(QFont("Arial", 28))
        icon_label.setFixedSize(50, 50)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1e88e5, stop:1 #1976d2);
                border-radius: 10px;
                padding: 8px;
            }
        """)
        title_row.addWidget(icon_label)

        title_label = QLabel("User Statistics Report")
        style_header(title_label, color="#1e88e5", font_family="Arial", size=26)
        title_row.addWidget(title_label)
        title_row.addStretch()

        header_layout.addLayout(title_row)

        dates_row = QHBoxLayout()
        dates_row.setSpacing(12)
        dates_row.addStretch()

        sy_lbl = QLabel("School Year:")
        sy_lbl.setFont(QFont("Arial", 11))
        dates_row.addWidget(sy_lbl)

        self.school_year_combo = QComboBox()
        self.school_year_combo.setEditable(False)
        self.school_year_combo.setFixedHeight(30)
        try:
            self.school_year_combo.setStyleSheet("""
                QComboBox {
                    background-color: white;
                    color: black;
                }

                QComboBox QAbstractItemView {
                    background-color: white;
                    color: black;
                    selection-background-color: #1e88e5;
                    selection-color: black;   
                }

                QComboBox QAbstractItemView::item:selected {
                    background-color: #1e88e5;
                    color: black;
                }

                QComboBox QAbstractItemView::item:hover {
                    background-color: #bbdefb;
                    color: black;
                }
            """)
        except Exception:
            pass

        try:
            cur_year = datetime.now().year
            sy_options = []
            for y in range(cur_year + 1, cur_year - 8, -1):
                start = y - 1
                end = y
                sy_options.append(f"{start}\u2013{end}")
            for opt in sy_options:
                self.school_year_combo.addItem(opt)
        except Exception:
            try:
                self.school_year_combo.addItem("2025\u20132026")
            except Exception:
                pass

        try:
            idx = self.school_year_combo.findText("2025\u20132026")
            if idx != -1:
                self.school_year_combo.setCurrentIndex(idx)
        except Exception:
            pass

        dates_row.addWidget(self.school_year_combo)

        dates_row.addStretch()
        header_layout.addLayout(dates_row)

        main_layout.addWidget(header_frame)

        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #e8e8f0;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(25, 25, 25, 25)
        table_layout.setSpacing(15)

        table_title = QLabel("User Distribution Summary")
        table_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        table_title.setStyleSheet("color: #2d2848;")
        table_layout.addWidget(table_title)

        self.table = QTableWidget(4, 2)
        self.table.setHorizontalHeaderLabels(["User Role", "Count"])
        self.table.verticalHeader().setVisible(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        try:
            style_table(self.table)
        except Exception:
            self.table.setStyleSheet("""
                QTableWidget {
                    background: white;
                    border: none;
                    border-radius: 8px;
                    gridline-color: #e8e8f0;
                    font-size: 13pt;
                }
                QHeaderView::section {
                    background: #3b82c6;
                    color: white;
                    font-weight: bold;
                    border: none;
                    padding: 12px;
                    font-size: 13pt;
                }
                QTableWidget::item {
                    padding: 15px;
                    border-bottom: 1px solid #e8e8f0;
                }
                QTableWidget::item:selected {
                    background: transparent;
                }
            """)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setMinimumHeight(50)

        # Set row heights (reserve space for 5 visible rows)
        self._row_height = 55
        for i in range(5):
            try:
                self.table.setRowHeight(i, self._row_height)
            except Exception:
                pass

        # Disable vertical scrollbar and make table height fixed to show 5 rows
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        header_h = header.height() or 50
        frame_extra = 2
        # show 5 rows worth of height (keeps layout consistent)
        total_h = header_h + (self._row_height * 5) + frame_extra
        self.table.setFixedHeight(total_h)

        table_layout.addWidget(self.table)
        self._summary_frame = table_frame
        main_layout.addWidget(table_frame)

        # ============== TRANSACTIONS / EVIDENCE TABLE ==============
        tx_frame = QFrame()
        tx_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 12px;
                border: 1px solid #e8e8f0;
            }
        """)
        tx_layout = QVBoxLayout(tx_frame)
        tx_layout.setContentsMargins(25, 18, 25, 18)
        tx_layout.setSpacing(10)

        tx_title = QLabel("Full Transaction Log")
        tx_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        tx_title.setStyleSheet("color: #2d2848;")
        tx_layout.addWidget(tx_title)

        self.transactions_table = QTableWidget(0, 6)
        self.transactions_table.setHorizontalHeaderLabels([
            "Date & Time",
            "Action Performed",
            "Performed By",
            "Affected Account",
            "Validation",
            "Status"
        ])
        self.transactions_table.verticalHeader().setVisible(False)
        self.transactions_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        try:
            self.transactions_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.transactions_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
            self.transactions_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        except Exception:
            pass
        self.transactions_table.setAlternatingRowColors(True)

        try:
            style_table(self.transactions_table)
        except Exception:
            pass

        hdr = self.transactions_table.horizontalHeader()
        self.tx_hdr = hdr
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        try:
            self.transactions_table.setFixedHeight(300)
        except Exception:
            pass
        self.transactions_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        tx_layout.addWidget(self.transactions_table)

        # Pagination controls (UI only) — controller wires the logic
        pag_row = QHBoxLayout()
        pag_row.addStretch()

        self.prev_tx_btn = QPushButton("◀")
        self.prev_tx_btn.setFixedSize(36, 28)
        self.prev_tx_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pag_row.addWidget(self.prev_tx_btn)

        self.tx_page_label = QLabel("Page 1 of 1")
        self.tx_page_label.setFont(QFont("Arial", 10))
        self.tx_page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tx_page_label.setFixedWidth(120)
        pag_row.addWidget(self.tx_page_label)

        self.next_tx_btn = QPushButton("▶")
        self.next_tx_btn.setFixedSize(36, 28)
        self.next_tx_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pag_row.addWidget(self.next_tx_btn)

        pag_row.addStretch()
        tx_layout.addLayout(pag_row)

        main_layout.addWidget(tx_frame)

        # ============== EXPORT BUTTON SECTION ==============
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.export_btn = QPushButton("📄 Export Report as PDF")
        self.export_btn.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        self.export_btn.setFixedHeight(55)
        self.export_btn.setFixedWidth(280)
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1e88e5, stop:1 #1976d2);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 15px 30px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1976d2, stop:1 #1565c0);
            }
            QPushButton:pressed {
                background: #1565c0;
            }
        """)
        button_layout.addWidget(self.export_btn)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)
        main_layout.addStretch()

        # Initialize with empty data
        self.set_data(0, 0, 0, 0)
        self.set_transactions([])

    def set_school_year(self, sy_text: str):
        """Set the school year combo to the given display text if present."""
        try:
            if not getattr(self, 'school_year_combo', None):
                return
            idx = self.school_year_combo.findText(sy_text)
            if idx >= 0:
                self.school_year_combo.setCurrentIndex(idx)
        except Exception:
            pass

    def set_data(self, librarians: int, students: int, faculties: int, total: int):
        """Populate the table with user statistics"""
        rows = [
            ("Librarians", str(librarians)),
            ("Students", str(students)),
            ("Faculties", str(faculties)),
            ("Total Users", str(total))
        ]

        self.table.setRowCount(len(rows))


        for i, (role, count) in enumerate(rows):
            role_item = QTableWidgetItem(role)
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            role_item.setFont(QFont("Arial", 13))

            count_item = QTableWidgetItem(str(count))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            count_item.setFont(QFont("Arial", 14, QFont.Weight.Bold))

            if i == 3:  # Total row
                role_item.setFont(QFont("Arial", 14, QFont.Weight.Bold))
                role_item.setForeground(QColor("black"))
                count_item.setForeground(QColor("black"))

            self.table.setItem(i, 0, role_item)
            self.table.setItem(i, 1, count_item)

        # Ensure row heights for current row count
        try:
            for i in range(self.table.rowCount()):
                self.table.setRowHeight(i, self._row_height)
        except Exception:
            pass

    def set_transactions(self, transactions: list):
        """
        Populate the on-screen transactions table.

        Expects a list of dicts with keys (your controller can map these):
        - datetime / transaction_datetime
        - action_performed / action_type
        - performed_by
        - affected_account / target_label
        - validation / remarks
        - status_label / status_raw
        """
        tx = list(transactions or [])

        # Prevent sorting from moving rows while filling
        try:
            self.transactions_table.setSortingEnabled(False)
        except Exception:
            pass

        # IMPORTANT: fully reset to prevent span/row corruption after changing school year
        try:
            self.transactions_table.clearSpans()
        except Exception:
            pass
        self.transactions_table.clearContents()
        self.transactions_table.setRowCount(0)

        # No transactions: show placeholder row
        if not tx:
            self.transactions_table.setRowCount(1)
            placeholder = QTableWidgetItem("No transactions found")
            placeholder.setFlags(placeholder.flags() & ~Qt.ItemFlag.ItemIsEditable)
            try:
                placeholder.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
            except Exception:
                pass
            try:
                placeholder.setFont(QFont("Arial", 12, QFont.Weight.DemiBold))
            except Exception:
                pass

            self.transactions_table.setItem(0, 0, placeholder)
            try:
                self.transactions_table.setSpan(0, 0, 1, self.transactions_table.columnCount())
            except Exception:
                pass
            try:
                self.transactions_table.setRowHeight(0, 60)
            except Exception:
                pass
            return

        # Fill data rows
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
                cell.setFlags(cell.flags() & ~Qt.ItemFlag.ItemIsEditable)
                try:
                    cell.setToolTip(text)
                except Exception:
                    pass

                # Alignment + status color
                try:
                    if c == 5:
                        cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                        if stat.strip().lower() == "success":
                            cell.setForeground(QColor("#1e7e34"))
                        else:
                            cell.setForeground(QColor("#b02a37"))
                    else:
                        cell.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                except Exception:
                    pass

                self.transactions_table.setItem(r, c, cell)

        # Improve readability (wrap + row sizing)
        try:
            self.transactions_table.setWordWrap(True)
        except Exception:
            pass
        try:
            self.transactions_table.resizeRowsToContents()
        except Exception:
            pass
        # Ensure the transactions table starts at the top when shown
        try:
            self.transactions_table.scrollToTop()
        except Exception:
            try:
                self.transactions_table.verticalScrollBar().setValue(0)
            except Exception:
                pass
        try:
            # Ensure scroll position is at the top in all cases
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
            try:
                self.prev_tx_btn.setEnabled(page > 1)
            except Exception:
                pass
            try:
                self.next_tx_btn.setEnabled(page < total_pages)
            except Exception:
                pass
        except Exception:
            try:
                self.tx_page_label.setText("Page 1 of 1")
            except Exception:
                pass

    REPORT_HTML_TEMPLATE = """
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset='UTF-8'/>
        <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: Arial, Helvetica, sans-serif;
            color: #222;
            background: white;
            padding: 15px; 
        }}

        .header {{
            text-align: center;
            margin-bottom: 28px;
            padding-bottom: 16px;
            border-bottom: 3px solid #1e88e5;
        }}

        h1 {{
            font-size: 30pt;
            color: #1e88e5;
            margin-bottom: 8px;
            font-weight: bold;
            letter-spacing: 2px;
        }}

        h2 {{
            font-size: 15pt;
            color: #333;
            margin-bottom: 7px;
            font-weight: 600;
        }}

        .meta {{
            color: #666;
            font-size: 11pt;
            font-style: italic;
            margin-top: 2px;
        }}

        .table-container.summary {{
            margin: 18px auto 0 auto;
            width: 50%;
            text-align: center;
        }}

        .table-container.transactions {{
            margin: 12px 0 0 0; 
            width: 100%;
        }}

        table.report {{
            width: 100%;
            border-collapse: collapse;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin: 0 auto;
        }}

        table.report thead th {{
            background: #3b82c6;
            color: white;
            padding: 14px;
            font-weight: bold;
            font-size: 13pt;
            text-align: left;
            border: none;
        }}

        table.report thead th:last-child {{
            text-align: center;
        }}

        table.report tbody td {{
            padding: 14px;
            border-bottom: 1px solid #e0e0e0;
            font-size: 12.5pt;
        }}

        table.report tbody td:last-child {{
            text-align: center;
            font-weight: 600;
        }}

        table.report tbody tr:nth-child(odd) {{
            background: #f9f9f9;
        }}

        table.report tbody tr:nth-child(even) {{
            background: white;
        }}

        .total-row td {{
            background: #3b82c6 !important;
            color: white !important;
            font-weight: bold !important;
            font-size: 13pt !important;
            padding: 16px !important;
            border: none !important;
        }}

        .page-break {{
            page-break-before: always;   
            break-before: page;          
            height: 0;
            margin: 0;
            padding: 0;
        }}

        .tx-list {{
            width: 100%;
            margin-top: 4px;
        }}

        .tx-card {{
            width: 100%;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            margin: 0 0 8px 0;
            overflow: hidden;
            page-break-inside: avoid;
        }}

        .tx-head {{
            background: #3b82c6;
            color: #fff;
            padding: 6px 8px;
            font-size: 9pt;
            font-weight: 700;
        }}

        .tx-head-row {{
            width: 100%;
            border-collapse: collapse;
        }}

        .tx-head-row td {{
            color: #fff;
            font-size: 9pt;
            font-weight: 700;
            padding: 0 6px;
            vertical-align: top;
        }}

        .tx-head-row td.right {{
            text-align: right;
            white-space: nowrap;
        }}

        .tx-body {{
            padding: 8px 8px;
            font-size: 9pt;
            line-height: 1.2;
        }}

        .tx-line {{
            margin: 4px 0;
        }}

        .tx-label {{
            font-weight: 700;
            color: #222;
            display: inline-block;
            width: 110px;
        }}

        .tx-value {{
            color: #222;
            display: inline-block;
            max-width: 60%;
        }}

        .tx-status-success {{
            color: #1e7e34;
            font-weight: 700;
        }}

        .tx-status-failed {{
            color: #b02a37;
            font-weight: 700;
        }}

        .footer {{
            margin-top: 12px;
            text-align: center;
            color: #888;
            font-size: 9pt;
            padding-top: 10px;
            border-top: 1px solid #ddd;
            position: fixed;
            bottom: 12px;
            left: 0;
            right: 0;
        }}
        </style>
        </head>

        <body>
        <div class='header'>
            <h1>BOOKTRACK SYSTEM</h1>
            <h2>User Statistics Report</h2>
            <div class='meta'>Generated on: {generated_text}</div>
            <div class='meta'>Prepared by: {admin_name}</div>
            {school_year_block}
        </div>

        <div class='table-container summary'>
            <table class='report'>
            <thead>
                <tr>
                    <th>User Role</th>
                    <th>Count</th>
                </tr>
            </thead>
            <tbody>
                <tr><td>Librarians</td><td>{librarians}</td></tr>
                <tr><td>Students</td><td>{students}</td></tr>
                <tr><td>Faculties</td><td>{faculties}</td></tr>
                <tr class='total-row'><td>Total Users in System</td><td>{total}</td></tr>
            </tbody>
            </table>
        </div>

        <div class="page-break"></div>

        <div class='table-container transactions'>
            <h2 style='text-align:left; color:#333; margin-bottom:10px;'>Full Transaction Log</h2>

            <div class="tx-list">
                {transactions_block}
            </div>
        </div>

        <div class='footer'>
            <p>This report is automatically generated by BookTrack System</p>
        </div>
        </body>
        </html>
"""

    def _build_transactions_html(self, transactions: list) -> str:
        """Build HTML block for transactions list (used for printing/export)."""

        try:
            if not transactions:
                return "<div style='color:#666;'>No transactions found</div>"

            rows = []

            for r in (transactions or []):
                try:
                    dt_str = str(r.get('datetime') or '')
                    action_performed = str(r.get('action_performed') or '')
                    performed_by = str(r.get('performed_by') or '')
                    affected = str(r.get('affected_account') or '')
                    validation = str(r.get('validation') or '')

                    # ✅ FIXED STATUS DETECTION
                    status_value = (
                        r.get('status_label')
                        or r.get('status_raw')
                        or r.get('status')
                        or ''
                    )

                    status_clean = str(status_value).strip().lower()

                    if status_clean in ('success', 'ok', 'completed', 'true', '1'):
                        status_html = "<span style='color:#1e7e34; font-weight:600;'>Success</span>"
                    else:
                        status_html = "<span style='color:#b02a37; font-weight:600;'>Failed</span>"

                    row_html = (
                        f"<tr>"
                        f"<td style='padding:12px; vertical-align:top;'>{dt_str}</td>"
                        f"<td style='padding:12px; vertical-align:top;'>{action_performed}</td>"
                        f"<td style='padding:12px; vertical-align:top;'>{performed_by}</td>"
                        f"<td style='padding:12px; vertical-align:top;'>{affected}</td>"
                        f"<td style='padding:12px; vertical-align:top;'>{validation}</td>"
                        f"<td style='padding:12px; text-align:center; vertical-align:top;'>{status_html}</td>"
                        f"</tr>"
                    )

                    rows.append(row_html)

                except Exception:
                    continue

            th = (
                "<table class='report' style='width:100%; margin-top:8px; border-collapse:collapse;'>"
                "<thead><tr>"
                "<th style='padding:12px; text-align:left;'>Date &amp; Time</th>"
                "<th style='padding:12px; text-align:left;'>Action Performed</th>"
                "<th style='padding:12px; text-align:left;'>Performed By</th>"
                "<th style='padding:12px; text-align:left;'>Affected Account</th>"
                "<th style='padding:12px; text-align:left;'>Validation</th>"
                "<th style='padding:12px; text-align:center;'>Status</th>"
                "</tr></thead><tbody>"
            )

            return th + (
                ''.join(rows)
                or "<tr><td colspan='6' style='padding:12px;'>No transactions found</td></tr>"
            ) + "</tbody></table>"
        except Exception:
            return "<div style='color:#666;'>Unable to load transaction log.</div>"

    def render_report_html(self, generated_text, date_range_text, librarians, students, faculties, total, admin_name='', transactions=None):
        try:
            admin_block = (admin_name or '').strip()
            admin_display = admin_block if admin_block else 'Admin'

            sy = ""
            try:
                sy = str(self.school_year_combo.currentText() or "").strip()
            except Exception:
                sy = ""
            school_year_block = f"<div class='meta'>School Year: {sy}</div>" if sy else ""

            tx_html = self._build_transactions_html(transactions or [])

            return self.REPORT_HTML_TEMPLATE.format(
                generated_text=generated_text,
                admin_name=admin_display,
                school_year_block=school_year_block,
                librarians=librarians,
                students=students,
                faculties=faculties,
                total=total,
                transactions_block=tx_html,
            )
        except Exception:
            return (
                "<html><body style='font-family:Arial;'>"
                "<h2>BOOKTRACK SYSTEM</h2>"
                "<p>Report could not be rendered.</p>"
                "</body></html>"
            )

    def export_report_pdf_file(self, generated_text, date_range_text, librarians, students, faculties, total,
                               admin_name='', transactions=None, transactions_html=''):
        """Handle PDF export (UI-related). Receives already-prepared HTML/data from controller."""
        try:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\nView: export_report_pdf_file invoked at {datetime.now().isoformat()}\n")
            except Exception:
                pass
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Save User Statistics Report",
                "user_statistics_report.pdf",
                "PDF Files (*.pdf)"
            )
            if not filename:
                return False

            try:
                if not str(filename).lower().endswith('.pdf'):
                    filename = f"{filename}.pdf"
            except Exception:
                pass

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            printer.setPageOrientation(QPageLayout.Orientation.Landscape)
            margins = QMarginsF(20, 20, 20, 20)
            printer.setPageMargins(margins, QPageLayout.Unit.Millimeter)
            printer.setResolution(300)

            tx_arg = transactions if transactions is not None else transactions_html
            html = self.render_report_html(
                generated_text, date_range_text, librarians, students, faculties, total,
                admin_name, tx_arg
            )

            doc = QTextDocument()
            doc.setDefaultFont(QFont('Arial', 11))
            try:
                doc.setPageSize(printer.pageRect(QPrinter.Unit.Point).size())
            except Exception:
                pass
            doc.setHtml(html)
            doc.print(printer)

            try:
                abs_path = str(Path(filename).resolve())
            except Exception:
                abs_path = filename

            if os.path.exists(filename):
                try:
                    self.show_information("Export Complete", f"Report exported successfully to:\n{abs_path}")
                except Exception:
                    pass
            else:
                try:
                    self.show_warning(
                        "Export Report",
                        f"Export reported success but file was not found at:\n{abs_path}\n"
                        f"Please check write permissions or try again."
                    )
                except Exception:
                    pass
            return True
        except Exception:
            try:
                import traceback as _tb
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\nExport PDF failed:\n')
                    _f.write(_tb.format_exc())
            except Exception:
                pass
            try:
                self.show_critical("Export Failed", "Failed to generate report")
            except Exception:
                pass
            return False

    def show_critical(self, title, message):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(self, title, message)
        except Exception:
            pass

    def show_warning(self, title, message):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, title, message)
        except Exception:
            pass

    def show_information(self, title, message):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(self, title, message)
        except Exception:
            pass

    def ask_confirm(self, title, message):
        try:
            from PyQt6.QtWidgets import QMessageBox
            res = QMessageBox.question(
                self, title, message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            return res == QMessageBox.StandardButton.Yes
        except Exception:
            return False
