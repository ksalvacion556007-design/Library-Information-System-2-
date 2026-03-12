#controllers/librarian_Borrowing_controller.py 

from datetime import date, timedelta
import threading
from utils import csv_utils as borrowing_csv
from models.librarian_borrowing_model import LibrarianBorrowingModel
from controllers.librarian_BorrowingPopUps_controller import BorrowingPopUpsController
from views.librarian_Borrowing_view import LibrarianBorrowingView
from views.librarian_BorrowingPopUps_view import (
    RecordBorrowingPopup,
    RecordReturnPopup,
    UpdateBorrowingPopup,
    ConfirmDeleteBorrowingPopup,
    BorrowingDetailsPopup,
)
from utils.app_signals import app_signals
from models.borrowing_service import BorrowingService
from models.transaction_log_model import insert_transaction


class LibrarianBorrowingController:
    def __init__(self, view: LibrarianBorrowingView, dashboard_controller=None):
        self.view = view
        self.dashboard_controller = dashboard_controller
        self.model = LibrarianBorrowingModel()
        self.popups_controller = BorrowingPopUpsController(self.model)
        self.service = BorrowingService(self.model)

        self.view._on_edit_clicked = self.open_edit_popup_by_id
        self.view._on_delete_clicked = self.open_delete_popup_by_id
        self.view._on_view_clicked = self.open_view_popup_by_id

        try:
            self.view.search_input.textChanged.connect(lambda _: self._apply_filters())
            self.view.status_filter.currentTextChanged.connect(lambda _: self._apply_filters())
        except Exception:
            pass

        try:
            self.view.record_borrow_btn.clicked.connect(self.open_record_borrowing_popup)
        except Exception:
            pass

        try:
            self.view.export_users_btn.clicked.connect(self.export_borrowing_records_to_csv)
        except Exception:
            pass

        try:
            self.view.import_btn.clicked.connect(self.import_borrowing_records_from_csv)
        except Exception:
            pass

        self._raw_records = []
        self.load_records()

        self._cached_available_books = None
        self._cached_all_books = None
        self._cached_users = None
        self._cached_active_records = None
        try:
            self._start_background_prefetch()
        except Exception:
            pass

        try:
            try:
                app_signals.book_data_changed.disconnect(self._on_external_book_data_changed)
            except Exception:
                pass
            app_signals.book_data_changed.connect(self._on_external_book_data_changed)
        except Exception:
            pass
        try:
            try:
                app_signals.archive_data_changed.disconnect(self._on_external_book_data_changed)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self._on_external_book_data_changed)
        except Exception:
            pass

    def _get_actor_user_id(self):
        try:
            dc = getattr(self, "dashboard_controller", None)
            if not dc:
                return None

            for attr in ("user_id", "current_user_id", "logged_in_user_id", "actor_user_id"):
                val = getattr(dc, attr, None)
                if val is not None:
                    try:
                        return int(val)
                    except Exception:
                        pass

            for attr in ("current_user", "logged_in_user", "user", "session_user", "active_user"):
                obj = getattr(dc, attr, None)
                if isinstance(obj, dict):
                    for key in ("id", "user_id", "pk"):
                        val = obj.get(key)
                        if val is not None:
                            try:
                                return int(val)
                            except Exception:
                                pass
            return None
        except Exception:
            return None

    def _emit_transaction_logged(self):
        try:
            app_signals.transaction_logged.emit({})
        except Exception:
            pass

    def _log_tx(self, action_type, target_label, remarks, status="Success", target_table="borrow_records", target_record_id=None):
        """Controller-only tx logging. Passes the logged-in librarian's user ID."""
        try:
            insert_transaction(
                action_type=action_type,
                module="Borrowing",
                user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                target_label=str(target_label or ""),
                remarks=str(remarks or ""),
                status=status,
                actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                target_table=target_table,
                target_record_id=target_record_id,
            )
        except Exception:
            pass
        self._emit_transaction_logged()

    def _on_external_book_data_changed(self):
        try:
            self.load_records()
        except Exception:
            pass

    def load_records(self):
        try:
            def _fetch():
                try:
                    records = self.model.get_all_borrow_records() or []
                    normalized = self.service.normalize_records(records)
                except Exception:
                    normalized = []

                try:
                    if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                        try:
                            self.view.schedule_sync(lambda: self._apply_loaded_records(normalized), delay_ms=0)
                        except Exception:
                            try:
                                self._apply_loaded_records(normalized)
                            except Exception:
                                pass
                    else:
                        try:
                            self._apply_loaded_records(normalized)
                        except Exception:
                            pass
                except Exception:
                    try:
                        self._apply_loaded_records(normalized)
                    except Exception:
                        pass

            threading.Thread(target=_fetch, daemon=True).start()
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to start loading records: {e}")
            except Exception:
                pass

    def reload_records_now(self):
        """Synchronous reload intended to be called from main thread to ensure view population."""
        try:
            records = self.model.get_all_borrow_records() or []
            normalized = self.service.normalize_records(records)
        except Exception:
            normalized = []
        try:
            self._apply_loaded_records(normalized)
        except Exception:
            pass

    def _apply_loaded_records(self, normalized):
        try:
            self._raw_records = normalized or []

            statuses = ["All", "borrowed", "returned", "overdue"]
            try:
                self.view.set_status_filter_items(statuses)
            except Exception:
                pass

            try:
                self.view.set_borrowing_records(self._raw_records)
            except Exception:
                pass

            try:
                app_signals.book_data_changed.emit()
            except Exception:
                pass
            try:
                app_signals.borrowing_data_changed.emit(True)
            except Exception:
                pass
            try:
                app_signals.inventory_stats_changed.emit(True)
            except Exception:
                pass
            try:
                self._notify_dashboard_refresh()
            except Exception:
                pass
        except Exception as e:
            try:
                self.view.show_error("Error", f"Failed to apply loaded records: {e}")
            except Exception:
                pass

    def _notify_dashboard_refresh(self):
        """Notify owning dashboard controller (if provided) to refresh stats/reports."""
        try:
            if getattr(self, "dashboard_controller", None):
                try:
                    if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                        try:
                            self.view.schedule_sync(lambda: self.dashboard_controller.update_dashboard_stats(), delay_ms=80)
                        except Exception:
                            try:
                                self.dashboard_controller.update_dashboard_stats()
                            except Exception:
                                pass
                    else:
                        try:
                            self.dashboard_controller.update_dashboard_stats()
                        except Exception:
                            pass
                except Exception:
                    try:
                        self.dashboard_controller.update_dashboard_stats()
                    except Exception:
                        pass

                try:
                    if hasattr(self.dashboard_controller, "librarian_reports_controller") and self.dashboard_controller.librarian_reports_controller:
                        if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                            try:
                                self.view.schedule_sync(lambda: self.dashboard_controller.librarian_reports_controller.set_data(), delay_ms=140)
                            except Exception:
                                try:
                                    self.dashboard_controller.librarian_reports_controller.set_data()
                                except Exception:
                                    pass
                        else:
                            try:
                                self.dashboard_controller.librarian_reports_controller.set_data()
                            except Exception:
                                pass
                except Exception:
                    try:
                        if hasattr(self.dashboard_controller, "librarian_reports_controller") and self.dashboard_controller.librarian_reports_controller:
                            self.dashboard_controller.librarian_reports_controller.set_data()
                    except Exception:
                        pass
        except Exception:
            pass

    def _apply_filters(self):
        """Apply search and status filters then refresh the view."""
        try:
            query = (self.view.search_input.text() or "").strip()
            status = (self.view.status_filter.currentText() or "").strip()
            filtered = self.model.filter_records(self._raw_records or [], query=query, status=status)
            self.view.set_borrowing_records(filtered)
        except Exception:
            pass

    def _start_background_prefetch(self):
        """Fetch commonly used lists in a background thread and refresh on book data change."""
        def fetch():
            try:
                self._cached_available_books = self.popups_controller.get_available_books() or []
            except Exception:
                self._cached_available_books = None
            try:
                self._cached_all_books = self.popups_controller.get_all_books() or []
            except Exception:
                self._cached_all_books = None
            try:
                self._cached_users = self.popups_controller.get_all_users() or []
            except Exception:
                self._cached_users = None
            try:
                self._cached_active_records = self.popups_controller.get_active_borrowed_records() or []
            except Exception:
                self._cached_active_records = None

            try:
                app_signals.popup_cache_ready.emit(
                    self._cached_available_books,
                    self._cached_all_books,
                    self._cached_users,
                    self._cached_active_records,
                )
            except Exception:
                pass

        threading.Thread(target=fetch, daemon=True).start()

        try:
            def _refresh():
                try:
                    threading.Thread(target=fetch, daemon=True).start()
                except Exception:
                    pass
            app_signals.book_data_changed.connect(lambda: _refresh())
        except Exception:
            pass

    def open_record_borrowing_popup(self):
        try:
            books = (self._cached_available_books if getattr(self, "_cached_available_books", None) is not None else None) or self.popups_controller.get_available_books() or []
            users = (self._cached_users if getattr(self, "_cached_users", None) is not None else None) or self.popups_controller.get_all_users() or []
            popup = RecordBorrowingPopup(books, users, parent=self.view)

            def on_save():
                data = popup.get_input_data()
                try:
                    new_id = self.popups_controller.record_borrowing(
                        int(data.get("user_id") or 0),
                        int(data.get("book_id") or 0),
                        data.get("borrow_date"),
                        data.get("due_date"),
                    )
                    popup.accept()

                    try:
                        if new_id:
                            rec = None
                            try:
                                rec = self.popups_controller.get_record_by_id(int(new_id))
                            except Exception:
                                rec = None
                            if rec:
                                norm = self.service.normalize_records([rec]) or []
                                if norm:
                                    self._raw_records = norm + (self._raw_records or [])
                                    self.view.set_borrowing_records(self._raw_records)
                    except Exception:
                        pass

                    try:
                        if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                            try:
                                self.view.schedule_sync(lambda: self.load_records(), delay_ms=0)
                            except Exception:
                                self.load_records()
                        else:
                            self.load_records()
                    except Exception:
                        self.load_records()

                    try:
                        app_signals.book_data_changed.emit()
                    except Exception:
                        pass
                    try:
                        app_signals.borrowing_data_changed.emit(True)
                    except Exception:
                        pass
                    try:
                        app_signals.inventory_stats_changed.emit(True)
                    except Exception:
                        pass
                    try:
                        app_signals.borrowing_data_changed.emit(True)
                    except Exception:
                        pass
                    try:
                        app_signals.inventory_stats_changed.emit(True)
                    except Exception:
                        pass
                    try:
                        self._notify_dashboard_refresh()
                    except Exception:
                        pass

                    self._log_tx(
                        action_type="BORROW",
                        target_label="Borrow Record",
                        remarks="Borrowing recorded",
                        status="Success",
                        target_table="borrow_records",
                        target_record_id=int(new_id) if new_id else None,
                    )

                    self.view.show_info("Success", "Borrowing recorded.")
                except Exception as e:
                    self._log_tx(
                        action_type="BORROW",
                        target_label="Borrow Record",
                        remarks=str(e),
                        status="Failed",
                        target_table="borrow_records",
                        target_record_id=None,
                    )
                    self.view.show_error("Error", str(e))

            popup.save_btn.clicked.connect(on_save)
            popup.exec()
        except Exception as e:
            self.view.show_error("Error", str(e))

    def open_view_popup_by_id(self, record_id):
        """Show details dialog; if DB record exists, allow return."""
        try:
            record = None
            source = None
            try:
                record = self.popups_controller.get_record_by_id(record_id)
                source = "db" if record else None
            except Exception:
                record = None

            if not record:
                record = self.model.find_local_record(self._raw_records or [], record_id)
                if record:
                    source = "local"

            if not record:
                self.view.show_warning("Not found", "Record not found")
                return

            popup = BorrowingDetailsPopup(record, parent=self.view)

            def on_return_clicked():
                try:
                    if source == "db":
                        is_late, late_days = self.popups_controller.record_return(int(record_id), date.today().isoformat())
                        popup.accept()

                        try:
                            self._raw_records = self.model.mark_local_return(self._raw_records or [], record_id, date.today().isoformat())
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass

                        try:
                            if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                                self.view.schedule_sync(lambda: self.load_records(), delay_ms=0)
                            else:
                                self.load_records()
                        except Exception:
                            self.load_records()

                        try:
                            app_signals.book_data_changed.emit()
                        except Exception:
                            pass
                            try:
                                app_signals.borrowing_data_changed.emit(True)
                            except Exception:
                                pass
                            try:
                                app_signals.inventory_stats_changed.emit(True)
                            except Exception:
                                pass
                        try:
                            app_signals.archive_data_changed.emit(True)
                        except Exception:
                            pass
                        try:
                            app_signals.borrowing_data_changed.emit(True)
                        except Exception:
                            pass
                        try:
                            app_signals.inventory_stats_changed.emit(True)
                        except Exception:
                            pass
                        try:
                            self._notify_dashboard_refresh()
                        except Exception:
                            pass

                        remark = "Book returned"
                        if is_late:
                            remark += f" (late by {late_days} day/s)"
                        self._log_tx(
                            action_type="RETURN",
                            target_label="Borrow Record",
                            remarks=remark,
                            status="Success",
                            target_table="borrow_records",
                            target_record_id=int(record_id),
                        )

                        msg = "Book returned successfully."
                        if is_late:
                            msg += f" Late by {late_days} day(s)."
                        self.view.show_info("Returned", msg)
                    else:
                        try:
                            self._raw_records = self.model.mark_local_return(self._raw_records or [], record_id)
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass
                        popup.accept()
                        self.view.show_info("Returned", "Imported record marked as returned.")
                except Exception as e:
                    self._log_tx(
                        action_type="RETURN",
                        target_label="Borrow Record",
                        remarks=str(e),
                        status="Failed",
                        target_table="borrow_records",
                        target_record_id=int(record_id) if str(record_id).isdigit() else None,
                    )
                    self.view.show_error("Error", str(e))

            try:
                popup.return_btn.clicked.connect(on_return_clicked)
            except Exception:
                pass

            popup.exec()

        except Exception as e:
            self.view.show_error("Error", str(e))

    def open_edit_popup_by_id(self, record_id):
        try:
            if not record_id:
                return

            record = None
            source = None
            try:
                record = self.popups_controller.get_record_by_id(record_id)
                source = "db" if record else None
            except Exception:
                record = None

            if not record:
                record = self.model.find_local_record(self._raw_records or [], record_id)
                if record:
                    source = "local"

            if not record:
                self.view.show_warning("Not found", "Record not found")
                return

            all_books = (self._cached_all_books if getattr(self, "_cached_all_books", None) is not None else None) or self.popups_controller.get_all_books() or []
            users = (self._cached_users if getattr(self, "_cached_users", None) is not None else None) or self.popups_controller.get_all_users() or []
            popup = UpdateBorrowingPopup(record, all_books, users, parent=self.view)

            def on_save():
                data = popup.get_input_data()
                try:
                    if source == "db":
                        self.popups_controller.update_borrowing_record(
                            int(record_id),
                            int(data.get("user_id") or 0),
                            int(data.get("book_id") or 0),
                            data.get("borrow_date"),
                            data.get("due_date"),
                            data.get("return_date") or None,
                        )
                        popup.accept()

                        try:
                            if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                                self.view.schedule_sync(lambda: self.load_records(), delay_ms=0)
                            else:
                                self.load_records()
                        except Exception:
                            self.load_records()

                        try:
                            app_signals.book_data_changed.emit()
                        except Exception:
                            pass
                            try:
                                app_signals.borrowing_data_changed.emit(True)
                            except Exception:
                                pass
                            try:
                                app_signals.inventory_stats_changed.emit(True)
                            except Exception:
                                pass
                        try:
                            self._notify_dashboard_refresh()
                        except Exception:
                            pass

                        self._log_tx(
                            action_type="UPDATE",
                            target_label="Borrow Record",
                            remarks="Borrow record updated",
                            status="Success",
                            target_table="borrow_records",
                            target_record_id=int(record_id),
                        )

                        self.view.show_info("Success", "Record updated.")
                    else:
                        updates = {
                            "user_id": data.get("user_id"),
                            "book_id": data.get("book_id"),
                            "borrow_date": data.get("borrow_date"),
                            "due_date": data.get("due_date"),
                            "return_date": data.get("return_date"),
                        }
                        try:
                            self._raw_records = self.model.update_local_record(self._raw_records or [], record_id, updates)
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass
                        popup.accept()
                        self.view.show_info("Success", "Imported record updated.")

                except Exception as e:
                    self._log_tx(
                        action_type="UPDATE",
                        target_label="Borrow Record",
                        remarks=str(e),
                        status="Failed",
                        target_table="borrow_records",
                        target_record_id=int(record_id) if str(record_id).isdigit() else None,
                    )
                    self.view.show_error("Error", str(e))

            popup.save_btn.clicked.connect(on_save)

            def on_return_clicked():
                try:
                    if source == "db":
                        is_late, late_days = self.popups_controller.record_return(int(record_id), date.today().isoformat())
                        popup.accept()

                        try:
                            self._raw_records = self.model.mark_local_return(self._raw_records or [], record_id, date.today().isoformat())
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass

                        try:
                            if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                                self.view.schedule_sync(lambda: self.load_records(), delay_ms=0)
                            else:
                                self.load_records()
                        except Exception:
                            self.load_records()

                        try:
                            app_signals.book_data_changed.emit()
                        except Exception:
                            pass
                        try:
                            app_signals.borrowing_data_changed.emit(True)
                        except Exception:
                            pass
                        try:
                            app_signals.inventory_stats_changed.emit(True)
                        except Exception:
                            pass
                        try:
                            self._notify_dashboard_refresh()
                        except Exception:
                            pass

                        remark = "Book returned"
                        if is_late:
                            remark += f" (late by {late_days} day/s)"
                        self._log_tx(
                            action_type="RETURN",
                            target_label="Borrow Record",
                            remarks=remark,
                            status="Success",
                            target_table="borrow_records",
                            target_record_id=int(record_id),
                        )

                        msg = "Book returned successfully."
                        if is_late:
                            msg += f" Late by {late_days} day(s)."
                        self.view.show_info("Returned", msg)
                    else:
                        try:
                            self._raw_records = self.model.mark_local_return(self._raw_records or [], record_id)
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass
                        popup.accept()
                        self.view.show_info("Returned", "Imported record marked as returned.")
                except Exception as e:
                    self._log_tx(
                        action_type="RETURN",
                        target_label="Borrow Record",
                        remarks=str(e),
                        status="Failed",
                        target_table="borrow_records",
                        target_record_id=int(record_id) if str(record_id).isdigit() else None,
                    )
                    self.view.show_error("Error", str(e))

            try:
                popup.return_btn.clicked.connect(on_return_clicked)
            except Exception:
                pass

            popup.exec()
        except Exception as e:
            self.view.show_error("Error", str(e))

    def open_delete_popup_by_id(self, record_id):
        try:
            if not record_id:
                return

            record = None
            source = None
            try:
                record = self.popups_controller.get_record_by_id(record_id)
                source = "db" if record else None
            except Exception:
                record = None

            if not record:
                record = self.model.find_local_record(self._raw_records or [], record_id)
                if record:
                    source = "local"

            if not record:
                self.view.show_warning("Not found", "Record not found")
                return

            if source == "db":
                if str(record.get("status") or "").lower() != "returned":
                    self.view.show_warning("Cannot delete", "Only records with 'Returned' status can be deleted.")
                    return

                popup = ConfirmDeleteBorrowingPopup(parent=self.view)
                if popup.exec():
                    try:
                        self.popups_controller.delete_borrowing_record(record_id)

                        try:
                            rid = int(record_id)
                            self._raw_records = [r for r in (self._raw_records or []) if int(r.get("record_id") or r.get("id") or 0) != rid]
                            self.view.set_borrowing_records(self._raw_records)
                        except Exception:
                            pass

                        try:
                            if getattr(self, "dashboard_controller", None) and getattr(self.dashboard_controller, "lib_archive_controller", None):
                                try:
                                    self.dashboard_controller.lib_archive_controller.load_archives()
                                except Exception:
                                    pass
                                try:
                                    if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                                        try:
                                            self.view.schedule_sync(
                                                lambda: getattr(self.dashboard_controller.lib_archive_controller, "load_archives", lambda: None)(),
                                                delay_ms=120
                                            )
                                        except Exception:
                                            try:
                                                getattr(self.dashboard_controller.lib_archive_controller, "load_archives", lambda: None)()
                                            except Exception:
                                                pass
                                    else:
                                        try:
                                            getattr(self.dashboard_controller.lib_archive_controller, "load_archives", lambda: None)()
                                        except Exception:
                                            pass
                                except Exception:
                                    pass
                        except Exception:
                            pass

                        try:
                            if hasattr(self, "view") and hasattr(self.view, "schedule_sync"):
                                try:
                                    self.view.schedule_sync(lambda: self.load_records(), delay_ms=0)
                                except Exception:
                                    self.load_records()
                            else:
                                self.load_records()
                        except Exception:
                            self.load_records()

                        try:
                            app_signals.book_data_changed.emit()
                        except Exception:
                            pass
                            try:
                                app_signals.borrowing_data_changed.emit(True)
                            except Exception:
                                pass
                            try:
                                app_signals.inventory_stats_changed.emit(True)
                            except Exception:
                                pass
                        try:
                            self._notify_dashboard_refresh()
                        except Exception:
                            pass

                        self._log_tx(
                            action_type="ARCHIVE",
                            target_label="Borrow Record",
                            remarks="Borrow record archived",
                            status="Success",
                            target_table="borrow_records",
                            target_record_id=int(record_id) if str(record_id).isdigit() else None,
                        )

                        self.view.show_info("Archived", "Record archived.")
                    except Exception as e:
                        self._log_tx(
                            action_type="ARCHIVE",
                            target_label="Borrow Record",
                            remarks=str(e),
                            status="Failed",
                            target_table="borrow_records",
                            target_record_id=int(record_id) if str(record_id).isdigit() else None,
                        )
                        self.view.show_error("Error", str(e))
            else:
                if self.view.confirm_prompt("Confirm Delete", "Delete this imported record?"):
                    try:
                        self._raw_records = self.model.delete_local_record(self._raw_records or [], record_id)
                        try:
                            self.view._all_records = self._raw_records
                        except Exception:
                            pass
                        self.view.set_borrowing_records(self._raw_records)
                        self.view.show_info("Deleted", "Imported record deleted.")
                    except Exception as e:
                        self.view.show_error("Error", str(e))

        except Exception as e:
            self.view.show_error("Error", str(e))

    def export_borrowing_records_to_csv(self):
        records = getattr(self.view, "_all_records", None) or getattr(self, "_raw_records", []) or []
        if not records:
            self.view.show_info("No Records", "No borrowing records to export.")
            return

        filename = self.view.get_save_filename("borrowing_records.csv")
        if not filename:
            return

        try:
            rows, fieldnames = self.model.prepare_csv_rows(records)
        except Exception as e:
            self.view.show_error("Export Error", f"Failed to prepare CSV rows: {e}")
            return

        try:
            borrowing_csv.write_csv(filename, rows, fieldnames)
            self.view.show_info("Exported", f"Exported {len(records)} records to {filename}")
        except Exception as e:
            self.view.show_error("Export Error", f"Failed to write CSV: {e}")

    def import_borrowing_records_from_csv(self):
        filename = self.view.get_open_filename()
        if not filename:
            return

        try:
            parsed = borrowing_csv.read_csv(filename)
        except Exception as e:
            self.view.show_error("Import Error", f"Failed to read CSV: {e}")
            return

        parsed_result = self.service.process_imported_rows(parsed)
        parsed_rows = parsed_result.get("parsed", [])
        title_counts = parsed_result.get("title_counts", {})

        saved_count = 0
        failed_rows = []

        for row in parsed_rows:
            try:
                id_val = row.get("id_val")
                name = row.get("name")
                title = row.get("title")
                status = row.get("status") or "borrowed"
                borrow_date = row.get("borrow_date")
                due_date = row.get("due_date")

                all_users = self.popups_controller.get_all_users() or []
                user_id = None
                for u in all_users:
                    if str(u.get("student_faculty_id") or u.get("id") or u.get("user_id") or "").strip() == str(id_val).strip():
                        user_id = int(u.get("user_id") or u.get("id") or 0)
                        break
                    if name and str(u.get("name") or "").strip().lower() == str(name).strip().lower():
                        user_id = int(u.get("user_id") or u.get("id") or 0)
                        break

                if not user_id:
                    try:
                        created_uid = self.popups_controller.create_user(name or "Imported User", id_val)
                        user_id = int(created_uid)
                    except Exception as e:
                        failed_rows.append((row, f"create_user_failed: {e}"))
                        continue

                all_books = self.popups_controller.get_all_books() or []
                book_id = None
                for b in all_books:
                    if str(b.get("title") or b.get("book_title") or "").strip().lower() == str(title).strip().lower():
                        book_id = int(b.get("book_id") or b.get("id") or 0)
                        break

                if not book_id:
                    try:
                        qty = max(1, title_counts.get((title or "").strip().lower(), 1))
                        created_bid = self.popups_controller.create_book(title or "Imported Book", None, qty)
                        book_id = int(created_bid)
                    except Exception as e:
                        failed_rows.append((row, f"create_book_failed: {e}"))
                        continue

                try:
                    new_id = self.popups_controller.record_borrowing(int(user_id), int(book_id), borrow_date, due_date)
                    saved_count += 1

                    self._log_tx(
                        action_type="BORROW",
                        target_label="Borrow Record",
                        remarks="Imported borrowing record",
                        status="Success",
                        target_table="borrow_records",
                        target_record_id=int(new_id) if new_id else None,
                    )

                    try:
                        if new_id:
                            rec = self.popups_controller.get_record_by_id(int(new_id))
                            norm = self.service.normalize_records([rec]) or []
                            if norm:
                                self._raw_records = (self._raw_records or [])
                                self._raw_records.insert(0, norm[0])
                                try:
                                    self.view._all_records = self._raw_records
                                except Exception:
                                    pass
                                try:
                                    self.view.set_borrowing_records(self._raw_records)
                                except Exception:
                                    pass
                    except Exception:
                        pass
                    continue
                except Exception as e:
                    failed_rows.append((row, f"persist_failed: {e}"))
                    self._log_tx(
                        action_type="BORROW",
                        target_label="Borrow Record",
                        remarks=f"Import failed: {e}",
                        status="Failed",
                        target_table="borrow_records",
                        target_record_id=None,
                    )
                    continue

            except Exception as e:
                failed_rows.append((row, str(e)))
                self._log_tx(
                    action_type="BORROW",
                    target_label="Borrow Record",
                    remarks=f"Import failed: {e}",
                    status="Failed",
                    target_table="borrow_records",
                    target_record_id=None,
                )

        try:
            self.load_records()
        except Exception:
            pass
        try:
            app_signals.book_data_changed.emit()
        except Exception:
            pass

        msg = f"Imported {parsed_result.get('imported', 0)} rows. Saved to DB: {saved_count}. Failed: {len(failed_rows)}."
        self.view.show_info("Imported", msg)