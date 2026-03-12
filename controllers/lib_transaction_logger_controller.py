#controllers/lib_transaction_logger_controller.py

from datetime import datetime
from views.librarian_Reports_view import LibrarianReportsView
from models.transaction_log_model import (
    select_transactions_librarian,
    count_transactions_librarian,
)
from models.librarian_borrowing_model import LibrarianBorrowingModel
from models.librarian_book_model import LibrarianBookModel
from utils.app_signals import app_signals


class LibTransactionLoggerController:
    LIB_TARGET_TABLES = [
        "books",
        "genres",
        "shelf_marks",
        "shelf_mark",
        "shelves",
        "shelf",
        "borrow_records",
        "borrowings",
        "borrowing",
        "classifications",
        "categories",
    ]

    LIB_MODULES = [
        "Borrowing",
        "Book Management",
        "Books",
        "Genre",
        "Shelf Mark",
        "Classification",
        "Archive",
        "Inventory",
    ]

    def __init__(self, dashboard_controller=None, view=None):
        self.dashboard_controller = dashboard_controller
        self.view = view or LibrarianReportsView()

        self.tx_page_size = 10
        self.tx_current_page = 1
        self._tx_total_pages = 1

        self._filtered_from = None
        self._filtered_to = None

        self._sum_available = 0
        self._sum_borrowed = 0
        self._sum_returned = 0

        self._user_name_cache = {}

        self.current_transactions = []

        try:
            self.view._on_export_clicked = self.export_report_pdf
            self.view._on_prev_page_clicked = lambda: self._change_page(-1)
            self.view._on_next_page_clicked = lambda: self._change_page(1)
            self.view._on_school_year_changed = self._on_school_year_changed
        except Exception:
            pass

        try:
            try:
                app_signals.transaction_logged.disconnect(self._on_transaction_logged)
            except Exception:
                pass
            app_signals.transaction_logged.connect(self._on_transaction_logged)
        except Exception:
            pass
        try:
            app_signals.book_data_changed.connect(lambda: self._load_summary())
        except Exception:
            pass

        try:
            if getattr(self.view, 'school_year_combo', None) is not None:
                try:
                    self.view.school_year_combo.currentIndexChanged.connect(lambda _=None: self._on_school_year_changed())
                except Exception:
                    pass
                try:
                    self._on_school_year_changed()
                except Exception:
                    pass
            else:
                try:
                    self._load_all()
                except Exception:
                    pass
        except Exception:
            try:
                self._load_all()
            except Exception:
                pass

    def _school_year_to_dates(self, sy_text):
        try:
            start, end = sy_text.replace("–", "-").split("-")
            start = int(start.strip())
            end = int(end.strip())
            return f"{start}-08-01", f"{end}-07-31"
        except Exception:
            return None, None

    def _on_school_year_changed(self):
        sy = ""
        try:
            sy = self.view.school_year_combo.currentText()
        except Exception:
            sy = ""

        fd, td = self._school_year_to_dates(sy)
        self._filtered_from = fd
        self._filtered_to = td
        self.tx_current_page = 1
        self._load_all()

    def _load_all(self):
        self._load_transactions()
        self._load_summary()

    def _format_dt(self, dt_val):
        if isinstance(dt_val, datetime):
            return dt_val.strftime("%B %d, %Y - %I:%M %p")
        try:
            s = str(dt_val).replace("T", " ").split(".")[0]
            dt_obj = datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")
            return dt_obj.strftime("%B %d, %Y - %I:%M %p")
        except Exception:
            return str(dt_val or "")

    def _lookup_user_by_id(self, user_id):
        if user_id is None:
            return None, None

        try:
            uid = int(user_id)
        except Exception:
            return None, None

        if uid in self._user_name_cache:
            return self._user_name_cache[uid]

        try:
            from database.connection import get_connection
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT name, role FROM users WHERE id = %s LIMIT 1", (uid,))
            row = cur.fetchone()
            conn.close()
            if row:
                result = (str(row.get("name") or "").strip(), str(row.get("role") or "").strip())
            else:
                result = (None, None)
            self._user_name_cache[uid] = result
            return result
        except Exception:
            return None, None

    def _format_transactions(self, rows_list):
        self._user_name_cache = {}

        out = []
        for r in (rows_list or []):
            try:
                dt_str = self._format_dt(r.get("transaction_datetime"))

                act = str(r.get("action_type") or "").strip().upper()
                module = str(r.get("module") or "").strip()
                table = str(r.get("target_table") or "").strip()
                target_label = str(r.get("target_label") or "").strip()

                action_map = {
                    "CREATE": "Added",
                    "INSERT": "Added",
                    "UPDATE": "Updated",
                    "DELETE": "Deleted",
                    "ARCHIVE": "Archived",
                    "RESTORE": "Restored",
                    "BORROW": "Borrowed",
                    "RETURN": "Returned",
                }
                verb = action_map.get(act, act.title() if act else "Action")

                tbl = table.lower()

                if act == "BORROW":
                    action_performed = "Borrowed Book"
                elif act == "RETURN":
                    action_performed = "Returned Book"
                elif "genre" in tbl:
                    action_performed = f"{verb} Genre"
                elif "shelf" in tbl:
                    action_performed = f"{verb} Shelf Mark"
                elif "book" in tbl:
                    action_performed = f"{verb} Book"
                elif "borrow" in tbl:
                    action_performed = f"{verb} Borrow Record"
                else:
                    action_performed = f"{verb} {module}" if module else verb

                affected_item = target_label
                if not affected_item:
                    if "genre" in tbl:
                        affected_item = "Genre"
                    elif "shelf" in tbl:
                        affected_item = "Shelf Mark"
                    elif "book" in tbl:
                        affected_item = "Book"
                    elif "borrow" in tbl:
                        affected_item = "Borrow Record"
                    else:
                        affected_item = module or table or ""

                status_raw = str(r.get("status") or "")
                ok = status_raw.strip().lower() in ("success", "ok", "completed", "true", "1")
                status_label = "Success" if ok else "Failed"

                actor_user_id = r.get("actor_user_id")
                actor_role = str(r.get("actor_role") or "").strip()

                direct_name, _ = self._lookup_user_by_id(actor_user_id)

                if direct_name:
                    display_role = actor_role.title() if actor_role else ""
                    performed_by = f"{direct_name} ({display_role})" if display_role else direct_name
                else:
                    perf_name = r.get("performer_name")
                    perf_role = str(r.get("performer_role") or "").strip()
                    if perf_name and perf_name.strip():
                        display_role = actor_role.title() if actor_role else perf_role.title()
                        performed_by = f"{perf_name.strip()} ({display_role})" if display_role else perf_name.strip()
                    else:
                        fallback_name = self._get_prepared_by()
                        if fallback_name:
                            display_role = actor_role.title() if actor_role else ""
                            performed_by = f"{fallback_name} ({display_role})" if display_role else fallback_name
                        else:
                            performed_by = "Librarian" if actor_user_id is None else str(actor_user_id)

                out.append({
                    "datetime": dt_str,
                    "action_performed": action_performed,
                    "performed_by": performed_by,
                    "affected_account": affected_item,
                    "validation": str(r.get("remarks") or ""),
                    "status_label": status_label,
                    "status_raw": status_raw,
                })
            except Exception:
                continue
        return out

    def _load_transactions(self):
        offset = (self.tx_current_page - 1) * self.tx_page_size

        rows = select_transactions_librarian(
            fd=self._filtered_from,
            td=self._filtered_to,
            limit=self.tx_page_size,
            offset=offset,
            actor_role="librarian",
            target_tables=self.LIB_TARGET_TABLES,
            modules=self.LIB_MODULES
        ) or []

        formatted = self._format_transactions(rows)

        try:
            self.current_transactions = list(formatted or [])
        except Exception:
            self.current_transactions = (formatted or [])

        try:
            self.view.set_transactions(formatted)
        except Exception:
            pass

        try:
            total = int(count_transactions_librarian(
                fd=self._filtered_from,
                td=self._filtered_to,
                actor_role="librarian",
                target_tables=self.LIB_TARGET_TABLES,
                modules=self.LIB_MODULES
            ) or 0)
            total_pages = max(1, (total + self.tx_page_size - 1) // self.tx_page_size)

            self._tx_total_pages = total_pages
            if self.tx_current_page > total_pages:
                self.tx_current_page = total_pages

            if getattr(self.view, "set_tx_pagination", None):
                self.view.set_tx_pagination(self.tx_current_page, total_pages)
        except Exception:
            pass

    def _load_summary(self):
        try:
            book_model = LibrarianBookModel()

            try:
                available = int(book_model.get_total_books() or 0)
            except Exception:
                available = 0

            if self._filtered_from and self._filtered_to:
                try:
                    bm = LibrarianBorrowingModel()
                    records = bm.get_borrow_records_by_date_range(self._filtered_from, self._filtered_to) or []
                    borrowed = len(records)

                    try:
                        all_records = bm.get_all_borrow_records() or []
                        returned = 0
                        for r in all_records:
                            rd = r.get('return_date')
                            rd_norm = bm.date_only(rd)
                            if rd_norm and self._filtered_from <= rd_norm <= self._filtered_to:
                                returned += 1
                    except Exception:
                        returned = sum(1 for r in records if r.get('return_date'))
                except Exception:
                    borrowed = 0
                    returned = 0
                try:
                    all_records = bm.get_all_borrow_records() or []
                    current_active = sum(1 for r in all_records if not r.get('return_date'))

                    active_at_end = 0
                    td = self._filtered_to
                    for r in all_records:
                        bd = bm.date_only(r.get('borrow_date'))
                        rd = bm.date_only(r.get('return_date'))
                        if not bd:
                            continue
                        if bd <= td:
                            if not rd or rd > td:
                                active_at_end += 1

                    initial_total = (available or 0) + current_active
                    available = max(0, initial_total - active_at_end)
                    if borrowed == 0 and returned == 0:
                        available = 0
                except Exception:
                    pass
            else:
                try:
                    borrowed = int(book_model.get_borrowed_books() or 0)
                except Exception:
                    borrowed = 0

                try:
                    returned = int(book_model.get_returned_books() or 0)
                except Exception:
                    returned = 0

            self._sum_available = available
            self._sum_borrowed = borrowed
            self._sum_returned = returned

            self.view.set_data(self._sum_available, borrowed, returned)
        except Exception:
            self._sum_available = 0
            self._sum_borrowed = 0
            self._sum_returned = 0
            try:
                self.view.set_data(0, 0, 0)
            except Exception:
                pass

    def _change_page(self, direction):
        if direction == -1 and self.tx_current_page > 1:
            self.tx_current_page -= 1
        elif direction == 1 and self.tx_current_page < int(getattr(self, "_tx_total_pages", 1) or 1):
            self.tx_current_page += 1
        self._load_transactions()

    def _on_transaction_logged(self, _):
        self._load_transactions()

    def _get_prepared_by(self):
        dc = getattr(self, "dashboard_controller", None)
        if not dc:
            return ""

        try:
            ud = getattr(dc, 'user_data', None)
            if isinstance(ud, dict):
                for k in ('name', 'full_name', 'username', 'display_name'):
                    try:
                        vv = ud.get(k)
                        if isinstance(vv, str) and vv.strip():
                            return vv.strip()
                    except Exception:
                        continue
        except Exception:
            pass

        for attr in ("prepared_by", "preparedBy", "current_user_name", "current_username", "user_name", "username", "display_name", "name"):
            try:
                v = getattr(dc, attr, None)
                if isinstance(v, str) and v.strip():
                    return v.strip()
            except Exception:
                pass

        for attr in ("current_user", "logged_in_user", "user", "session_user", "active_user"):
            try:
                u = getattr(dc, attr, None)
                if isinstance(u, dict):
                    for k in ("name", "full_name", "username", "display_name"):
                        vv = u.get(k)
                        if isinstance(vv, str) and vv.strip():
                            return vv.strip()
            except Exception:
                pass

        return ""

    def export_report_pdf(self):
        try:
            try:
                rows = select_transactions_librarian(
                    fd=self._filtered_from,
                    td=self._filtered_to,
                    limit=100000,
                    offset=0,
                    actor_role="librarian",
                    target_tables=self.LIB_TARGET_TABLES,
                    modules=self.LIB_MODULES
                ) or []
                transactions_for_export = self._format_transactions(rows or [])
            except Exception:
                transactions_for_export = []

            generated_text = datetime.now().strftime("%B %d, %Y at %I:%M %p")
            prepared_by = self._get_prepared_by()
            total = (self._sum_available or 0) + (self._sum_borrowed or 0)

            self.view.export_report_pdf_file(
                generated_text,
                "",
                self._sum_available,
                self._sum_borrowed,
                self._sum_returned,
                total,
                prepared_by,
                transactions=transactions_for_export
            )
        except Exception:
            pass