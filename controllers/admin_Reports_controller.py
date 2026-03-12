#controllers/admin_Reports_controller.py


import os
from datetime import datetime
from views.admin_Reports_view import AdminReportsView
from models.transaction_log_model import (
    select_transactions,
    count_transactions,
    ADMIN_ACCOUNT_MODULES,
    ADMIN_ACCOUNT_ACTIONS
)
from utils.app_signals import app_signals


class AdminReportsController:
    def __init__(self, user_model, dashboard_controller=None):

        self.user_model = user_model
        self.dashboard_controller = dashboard_controller
        self.view = AdminReportsView()

        self.tx_page_size = 10
        self.tx_current_page = 1
        self.tx_total_pages = 1
        self.tx_total_count = 0

        self._filtered_from = None
        self._filtered_to = None
        self._filtered_users = None

        self._loading_school_year = False
        self.current_transactions = []

        self.view.export_btn.clicked.connect(self.export_report_pdf)

        if hasattr(self.view, "prev_tx_btn"):
            self.view.prev_tx_btn.clicked.connect(
                lambda: self._change_tx_page(self.tx_current_page - 1)
            )

        if hasattr(self.view, "next_tx_btn"):
            self.view.next_tx_btn.clicked.connect(
                lambda: self._change_tx_page(self.tx_current_page + 1)
            )

        if hasattr(self.view, "school_year_combo"):
            self.view.school_year_combo.blockSignals(True)
            self.view.school_year_combo.blockSignals(False)
            self.view.school_year_combo.currentIndexChanged.connect(
                lambda _: self._on_school_year_changed()
            )

        app_signals.transaction_logged.connect(
            lambda _: self.load_transactions(
                self._filtered_from,
                self._filtered_to
            )
        )

        self._on_school_year_changed()

    def _on_school_year_changed(self):

        if self._loading_school_year:
            return

        try:
            self._loading_school_year = True

            sy_text = str(self.view.school_year_combo.currentText() or "")
            fd, td = self._school_year_to_dates(sy_text)

            if not fd or not td:
                return

            self._filtered_from = fd
            self._filtered_to = td

            self._load_summary(fd, td)
            self.load_transactions(fd, td)

        finally:
            self._loading_school_year = False

    def _school_year_to_dates(self, sy_text):

        try:
            parts = sy_text.replace("–", "-").split("-")
            if len(parts) != 2:
                return None, None

            start = int(parts[0].strip())
            end = int(parts[1].strip())

            fd = f"{start}-08-01"
            td = f"{end}-07-31"

            return fd, td
        except Exception:
            return None, None

    def _load_summary(self, fd=None, td=None):

        if fd and td:
            users = self.user_model.get_users_by_date_range(fd, td) or []
        else:
            users = self.user_model.get_all_users() or []

        librarians = 0
        students = 0
        faculties = 0

        for u in users:

            if int(u.get("is_archived") or 0) == 1:
                continue

            role = str(u.get("role") or "").lower()

            if "librarian" in role:
                librarians += 1
            elif "student" in role:
                students += 1
            elif "faculty" in role:
                faculties += 1

        total = librarians + students + faculties

        self.view.set_data(librarians, students, faculties, total)

        if self.dashboard_controller:
            self.dashboard_controller.set_dashboard_counts(
                librarians, students, faculties, total
            )

    def load_transactions(self, fd=None, td=None):

        page = self.tx_current_page
        page_size = self.tx_page_size
        offset = (page - 1) * page_size

        self.tx_total_count = count_transactions(fd, td)
        self.tx_total_pages = max(
            1,
            (self.tx_total_count + page_size - 1) // page_size
        )

        raw_rows = select_transactions(fd, td, page_size, offset)

        formatted = []

        for row in raw_rows:

            action_type = str(row.get("action_type") or "").upper()
            module = str(row.get("module") or "")
            performer = row.get("performer_name") or row.get("actor_user_id") or ""

            verb_map = {
                "CREATE": "Created",
                "UPDATE": "Updated",
                "ARCHIVE": "Archived",
                "DELETE": "Deleted",
                "RESTORE": "Restored"
            }

            verb = verb_map.get(action_type, action_type.title())
            action_performed = f"{verb} {module} Account"

            try:
                _raw = row.get('status')
                status_raw = str(_raw or '').strip()
            except Exception:
                status_raw = str(row.get('status') or '').strip()

            formatted.append({
                "datetime": str(row.get("transaction_datetime") or ""),
                "action_performed": action_performed,
                "performed_by": performer,
                "affected_account": row.get("target_label") or "",
                "validation": row.get("remarks") or "",
                "status_label": status_raw
            })

        self.current_transactions = formatted
        self.view.set_transactions(formatted)
        self.view.set_tx_pagination(page, self.tx_total_pages)

    def _change_tx_page(self, new_page):

        if new_page < 1:
            new_page = 1
        if new_page > self.tx_total_pages:
            new_page = self.tx_total_pages

        self.tx_current_page = new_page
        self.load_transactions(
            self._filtered_from,
            self._filtered_to
        )

    def export_report_pdf(self):

        librarians = 0
        students = 0
        faculties = 0

        users = self.user_model.get_all_users() or []

        for u in users:
            if int(u.get("is_archived") or 0) == 1:
                continue

            role = str(u.get("role") or "").lower()

            if "librarian" in role:
                librarians += 1
            elif "student" in role:
                students += 1
            elif "faculty" in role:
                faculties += 1

        total = librarians + students + faculties

        generated_text = datetime.now().strftime("%B %d, %Y at %I:%M %p")

        self.view.export_report_pdf_file(
            generated_text,
            "",
            librarians,
            students,
            faculties,
            total,
            transactions=self.current_transactions
        )