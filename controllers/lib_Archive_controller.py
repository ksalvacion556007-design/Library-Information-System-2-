#controllers/lib_Archive_controller.py

from database.connection import get_connection
from models.librarian_book_model import LibrarianBookModel
from models.librarian_classification_model import LibrarianClassificationModel
from models.lib_archive_model import LibArchiveModel
from utils.app_signals import app_signals
from models.transaction_log_model import insert_transaction 
import traceback as _tb

try:
    from views.lib_Archive_view import LibArchiveView
except Exception:
    LibArchiveView = None


class LibArchiveController:
    def __init__(self, dashboard_controller=None):
        self.dashboard_controller = dashboard_controller
        self.view = LibArchiveView()
        self.book_model = LibrarianBookModel()
        self.class_model = LibrarianClassificationModel()
        self.lib_model = LibArchiveModel()

        try:
            self.view._on_restore_clicked = self._on_restore_clicked
        except Exception:
            pass

        try:
            self.view.selector.currentTextChanged.connect(lambda _: self.load_archives())
        except Exception:
            pass

        try:
            self.view._on_view_shown = self.load_archives
        except Exception:
            pass

        try:
            try:
                app_signals.archive_data_changed.disconnect(self.load_archives)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self.load_archives)
        except Exception:
            pass

        self.load_archives()

    def load_archives(self):
        """Load archived rows from DB based on selected archive type."""
        try:
            typ = (self.view.current_type() or '').strip()
            columns, rows = self.lib_model.get_archives(typ)
            self.view.set_table(columns, rows)

        except Exception as e:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\nLibArchiveController.load_archives error:\n')
                    _f.write(_tb.format_exc())
            except Exception:
                pass
            try:
                self.view.show_error('Error', f'Failed to load archives: {e}')
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f'Failed to load archives: {e}\n')
                except Exception:
                    pass

    def _on_restore_clicked(self, archive_type, item_id):
        """Restore handler invoked by the view. archive_type is the displayed text from selector."""
        try:
            if not item_id:
                try:
                    self.view.show_warning('Restore', 'Invalid item selected for restore.')
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('Invalid item selected for restore.\n')
                    except Exception:
                        pass
                return

            typ = (archive_type or '').lower()

            conn = get_connection()
            cur = conn.cursor()

            if typ.startswith('genre'):
                table = 'genres'
                target_label = 'Genre'
            elif 'shelf' in typ:
                table = 'shelf_marks'
                target_label = 'Shelf Mark'
            elif typ.startswith('book'):
                table = 'books'
                target_label = 'Book'
            else:
                table = 'borrow_records'
                target_label = 'Borrow Record'

            success = False
            try:
                q = f"UPDATE {table} SET is_archived=0, archived_at=NULL, archived_by=NULL WHERE id=%s AND is_archived=1"
                cur.execute(q, (item_id,))
                conn.commit()
                success = cur.rowcount > 0
            except Exception:
                try:
                    q = f"UPDATE {table} SET is_archived=0, archived_at=NULL, deleted_by=NULL WHERE id=%s AND is_archived=1"
                    cur.execute(q, (item_id,))
                    conn.commit()
                    success = cur.rowcount > 0
                except Exception:
                    try:
                        q = f"UPDATE {table} SET is_archived=0 WHERE id=%s AND is_archived=1"
                        cur.execute(q, (item_id,))
                        conn.commit()
                        success = cur.rowcount > 0
                    except Exception:
                        success = False

            try:
                cur.close()
                conn.close()
            except Exception:
                pass

            if not success:
                try:
                    self.view.show_warning('Restore', 'Restore did not affect any rows (may already be active).')
                except Exception:
                    try:
                        with open('error_log.txt', 'a', encoding='utf-8') as _f:
                            _f.write('Restore did not affect any rows (may already be active).\n')
                    except Exception:
                        pass
                self.load_archives()
                return

            try:
                insert_transaction(
                    action_type="RESTORE",
                    module="Archive",
                    user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                    target_label=str(target_label or ""),
                    remarks="Restored from archive",
                    status="Success",
                    actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                    target_table=table,
                    target_record_id=item_id,
                )
            except Exception:
                pass
            try:
                app_signals.transaction_logged.emit({})
            except Exception:
                pass

            self.load_archives()

            try:
                if typ.startswith('genre'):
                    if self.dashboard_controller and hasattr(self.dashboard_controller, 'book_classifications_controller'):
                        ctrl = self.dashboard_controller.book_classifications_controller
                        try:
                            ctrl.load_genres_table()
                        except Exception:
                            pass
                        try:
                            if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                self.view.schedule_sync(lambda: getattr(ctrl, 'load_genres_table', lambda: None)(), delay_ms=120)
                            else:
                                try:
                                    getattr(ctrl, 'load_genres_table', lambda: None)()
                                except Exception:
                                    pass
                        except Exception:
                            try:
                                getattr(ctrl, 'load_genres_table', lambda: None)()
                            except Exception:
                                pass
                elif 'shelf' in typ:
                    if self.dashboard_controller and hasattr(self.dashboard_controller, 'book_classifications_controller'):
                        ctrl = self.dashboard_controller.book_classifications_controller
                        try:
                            ctrl.load_shelf_marks_table()
                        except Exception:
                            pass
                        try:
                            if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                self.view.schedule_sync(lambda: getattr(ctrl, 'load_shelf_marks_table', lambda: None)(), delay_ms=120)
                            else:
                                try:
                                    getattr(ctrl, 'load_shelf_marks_table', lambda: None)()
                                except Exception:
                                    pass
                        except Exception:
                            try:
                                getattr(ctrl, 'load_shelf_marks_table', lambda: None)()
                            except Exception:
                                pass
                elif typ.startswith('book'):
                    if self.dashboard_controller and hasattr(self.dashboard_controller, 'manage_books_controller'):
                        mctrl = self.dashboard_controller.manage_books_controller
                        try:
                            try:
                                restored = None
                                try:
                                    restored = mctrl.model.get_book_by_id(item_id)
                                except Exception:
                                    restored = None
                                if restored:
                                    try:
                                        try:
                                            current = mctrl.model.get_all_books() or []
                                        except Exception:
                                            current = []
                                        mctrl.view.set_books([restored] + current)
                                        try:
                                            mctrl._apply_buttons()
                                        except Exception:
                                            pass
                                    except Exception:
                                        pass
                            except Exception:
                                pass

                            if hasattr(mctrl, 'refresh_books'):
                                try:
                                    mctrl.refresh_books()
                                except Exception:
                                    pass
                            try:
                                mctrl.load_books_table()
                            except Exception:
                                pass
                        except Exception:
                            pass

                        try:
                            if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                try:
                                    self.view.schedule_sync(lambda: getattr(mctrl, 'refresh_books', getattr(mctrl, 'load_books_table', lambda: None))(), delay_ms=120)
                                except Exception:
                                    try:
                                        self.view.schedule_sync(lambda: getattr(mctrl, 'load_books_table', lambda: None)(), delay_ms=120)
                                    except Exception:
                                        pass
                            else:
                                try:
                                    getattr(mctrl, 'refresh_books', getattr(mctrl, 'load_books_table', lambda: None))()
                                except Exception:
                                    try:
                                        getattr(mctrl, 'load_books_table', lambda: None)()
                                    except Exception:
                                        pass
                        except Exception:
                            try:
                                getattr(mctrl, 'load_books_table', lambda: None)()
                            except Exception:
                                pass

                        try:
                            self.dashboard_controller.update_dashboard_stats()
                        except Exception:
                            pass
                        try:
                            if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                self.view.schedule_sync(lambda: getattr(self.dashboard_controller, 'update_dashboard_stats', lambda: None)(), delay_ms=180)
                            else:
                                try:
                                    getattr(self.dashboard_controller, 'update_dashboard_stats', lambda: None)()
                                except Exception:
                                    pass
                        except Exception:
                            try:
                                getattr(self.dashboard_controller, 'update_dashboard_stats', lambda: None)()
                            except Exception:
                                pass
                else:
                    if self.dashboard_controller and hasattr(self.dashboard_controller, 'borrowing_controller'):
                        bctrl = self.dashboard_controller.borrowing_controller
                        try:
                            try:
                                rec = None
                                try:
                                    rec = bctrl.popups_controller.get_record_by_id(item_id)
                                except Exception:
                                    rec = None
                                if rec:
                                    try:
                                        norm = bctrl.service.normalize_records([rec]) or []
                                        if norm:
                                            bctrl._raw_records = norm + (bctrl._raw_records or [])
                                            bctrl.view.set_borrowing_records(bctrl._raw_records)
                                    except Exception:
                                        pass
                            except Exception:
                                pass

                            try:
                                bctrl.load_records()
                            except Exception:
                                pass
                            try:
                                if getattr(self, 'view', None) is not None and hasattr(self.view, 'schedule_sync'):
                                    self.view.schedule_sync(lambda: getattr(bctrl, 'load_records', lambda: None)(), delay_ms=120)
                                else:
                                    try:
                                        getattr(bctrl, 'load_records', lambda: None)()
                                    except Exception:
                                        pass
                            except Exception:
                                try:
                                    getattr(bctrl, 'load_records', lambda: None)()
                                except Exception:
                                    pass
                        except Exception:
                            pass
            except Exception:
                pass

            try:
                app_signals.book_data_changed.emit()
            except Exception:
                pass
            try:
                app_signals.archive_data_changed.emit(True)
            except Exception:
                pass
            try:
                app_signals.inventory_stats_changed.emit(True)
            except Exception:
                pass

            try:
                self.view.show_info('Restored', 'Record restored successfully.')
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write('Record restored successfully (view notification failed)\n')
                except Exception:
                    pass

        except Exception as e:
            try:
                typ = (archive_type or '').lower()
                if typ.startswith('genre'):
                    table = 'genres'
                    target_label = 'Genre'
                elif 'shelf' in typ:
                    table = 'shelf_marks'
                    target_label = 'Shelf Mark'
                elif typ.startswith('book'):
                    table = 'books'
                    target_label = 'Book'
                else:
                    table = 'borrow_records'
                    target_label = 'Borrow Record'
                insert_transaction(
                    action_type="RESTORE",
                    module="Archive",
                    user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                    target_label=str(target_label or ""),
                    remarks=str(e),
                    status="Failed",
                    actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                    target_table=table,
                    target_record_id=item_id,
                )
                try:
                    app_signals.transaction_logged.emit({})
                except Exception:
                    pass
            except Exception:
                pass

            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write('\nLibArchiveController._on_restore_clicked error:\n')
                    _f.write(_tb.format_exc())
            except Exception:
                pass
            try:
                self.view.show_error('Restore Failed', str(e))
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f'Restore Failed: {e}\n')
                except Exception:
                    pass

    def archive_item(self, item_type, item_id, archived_by=None):
        try:
            typ = (item_type or '').lower()
            conn = get_connection()
            cur = conn.cursor()

            if typ.startswith('genre'):
                cnt = self.lib_model.count_books_for_genre(item_id)
                if int(cnt) > 0:
                    raise Exception('Cannot archive genre: it is referenced by active books.')
                table = 'genres'
            elif 'shelf' in typ:
                cnt = self.lib_model.count_books_for_shelf(item_id)
                if int(cnt) > 0:
                    raise Exception('Cannot archive shelf mark: it is referenced by active books.')
                table = 'shelf_marks'
            elif typ.startswith('book'):
                table = 'books'
            else:
                table = 'borrow_records'

            try:
                if archived_by:
                    q = f"UPDATE {table} SET is_archived=1, archived_at=NOW(), archived_by=%s WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
                    cur.execute(q, (archived_by, item_id))
                else:
                    q = f"UPDATE {table} SET is_archived=1, archived_at=NOW() WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
                    cur.execute(q, (item_id,))
                conn.commit()
            except Exception:
                try:
                    if archived_by:
                        q = f"UPDATE {table} SET is_archived=1, archived_at=NOW(), deleted_by=%s WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
                        cur.execute(q, (archived_by, item_id))
                    else:
                        q = f"UPDATE {table} SET is_archived=1, archived_at=NOW() WHERE id = %s AND (is_archived=0 OR is_archived IS NULL)"
                        cur.execute(q, (item_id,))
                    conn.commit()
                except Exception:
                    raise

            try:
                cur.close()
                conn.close()
            except Exception:
                pass

            self.load_archives()

            try:
                if typ.startswith('genre') and self.dashboard_controller and hasattr(self.dashboard_controller, 'book_classifications_controller'):
                    self.dashboard_controller.book_classifications_controller.load_genres_table()
                if 'shelf' in typ and self.dashboard_controller and hasattr(self.dashboard_controller, 'book_classifications_controller'):
                    self.dashboard_controller.book_classifications_controller.load_shelf_marks_table()
                if typ.startswith('book') and self.dashboard_controller and hasattr(self.dashboard_controller, 'manage_books_controller'):
                    if hasattr(self.dashboard_controller.manage_books_controller, 'refresh_books'):
                        self.dashboard_controller.manage_books_controller.refresh_books()
                    else:
                        self.dashboard_controller.manage_books_controller.load_books_table()
                if not typ.startswith('genre') and 'shelf' not in typ and self.dashboard_controller and hasattr(self.dashboard_controller, 'borrowing_controller'):
                    self.dashboard_controller.borrowing_controller.load_records()
            except Exception:
                pass

            try:
                app_signals.book_data_changed.emit()
            except Exception:
                pass
            try:
                app_signals.archive_data_changed.emit(True)
            except Exception:
                pass

            return True

        except Exception as e:
            raise
