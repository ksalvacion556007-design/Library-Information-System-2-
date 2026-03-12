#controllers/librarian_BookClassification_controller.py 

from utils.app_signals import app_signals
from models.librarian_classification_model import LibrarianClassificationModel
from views.librarian_BookClassification_view import LibrarianBookClassificationView
from views.librarian_ClassificationPopUps_view import (
    AddGenrePopup, EditGenrePopup,
    AddShelfMarkPopup, EditShelfMarkPopup,
    ConfirmDeletePopup
)
from controllers.librarian_ClassificationPopUps_controller import ClassificationPopUpsController
from models.transaction_log_model import insert_transaction


class LibrarianBookClassificationController:
    def __init__(self, view: LibrarianBookClassificationView, dashboard_controller=None):
        self.view = view
        self.model = LibrarianClassificationModel()
        self.popups_controller = ClassificationPopUpsController(self.model)

        self.dashboard_controller = dashboard_controller

        self.load_genres_table()
        self.load_shelf_marks_table()

        self.view.add_genre_btn.clicked.connect(self.open_add_genre_popup)
        self.view.edit_genre_btn.clicked.connect(self.open_edit_genre_popup)
        self.view.delete_genre_btn.clicked.connect(self.open_delete_genre_popup)
        self.view.genres_table.itemSelectionChanged.connect(self.update_genre_buttons_state)

        self.view.add_shelf_btn.clicked.connect(self.open_add_shelf_popup)
        self.view.edit_shelf_btn.clicked.connect(self.open_edit_shelf_popup)
        self.view.delete_shelf_btn.clicked.connect(self.open_delete_shelf_popup)
        self.view.shelf_marks_table.itemSelectionChanged.connect(self.update_shelf_buttons_state)

        try:
            try:
                app_signals.archive_data_changed.disconnect(self._on_archive_data_changed)
            except Exception:
                pass
            app_signals.archive_data_changed.connect(self._on_archive_data_changed)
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

    def _log_tx(self, action_type, module, target_table, target_record_id, target_label, remarks, status="Success"):
        try:
            insert_transaction(
                action_type=action_type,
                module=module,
                user_id=(self.dashboard_controller.user_data.get("id") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                actor_role=(self.dashboard_controller.user_data.get("role") if getattr(self, 'dashboard_controller', None) and getattr(self.dashboard_controller, 'user_data', None) else None),
                target_table=target_table,
                target_record_id=target_record_id,
                target_label=target_label,
                remarks=remarks,
                status=status
            )
            try:
                app_signals.transaction_logged.emit({})
            except Exception:
                pass
        except Exception:
            pass

    def _on_archive_data_changed(self, _):
        try:
            self.load_genres_table()
        except Exception:
            pass
        try:
            self.load_shelf_marks_table()
        except Exception:
            pass

    def load_genres_table(self):
        """Load and display all genres in the table"""
        genres = self.model.get_all_genres()
        self.view.set_genres(genres)
        self.update_genre_buttons_state()

    def load_shelf_marks_table(self):
        """Load and display all shelf marks in the table"""
        shelf_marks = self.model.get_all_shelf_marks()
        self.view.set_shelf_marks(shelf_marks)
        self.update_shelf_buttons_state()

    def update_genre_buttons_state(self):
        """Enable/disable genre edit and delete buttons based on selection"""
        selected = self.view.genres_table.selectionModel().hasSelection()
        self.view.edit_genre_btn.setEnabled(selected)
        self.view.delete_genre_btn.setEnabled(selected)

    def update_shelf_buttons_state(self):
        """Enable/disable shelf mark edit and delete buttons based on selection"""
        selected = self.view.shelf_marks_table.selectionModel().hasSelection()
        self.view.edit_shelf_btn.setEnabled(selected)
        self.view.delete_shelf_btn.setEnabled(selected)

    def open_add_genre_popup(self):
        """Open popup dialog to add a new genre"""
        popup = AddGenrePopup()

        def on_save():
            data = popup.get_input_data()
            genre_name = (data.get("genre_name") or "").strip()

            try:
                ok = self.popups_controller.add_genre(genre_name)
                popup.accept()

                if ok:
                    self._log_tx(
                        action_type="CREATE",
                        module="Genre",
                        target_table="genres",
                        target_record_id=None,
                        target_label=genre_name,
                        remarks="Added new genre",
                        status="Success"
                    )

                self.load_genres_table()

                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Genre added successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="CREATE",
                    module="Genre",
                    target_table="genres",
                    target_record_id=None,
                    target_label=genre_name,
                    remarks=f"Failed to add genre: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass

        popup.save_btn.clicked.connect(on_save)
        popup.exec()

    def open_edit_genre_popup(self):
        """Open popup dialog to edit selected genre"""
        selected_row = self.view.genres_table.currentRow()
        if selected_row < 0:
            return

        genre_id = int(self.view.genres_table.item(selected_row, 0).text())
        genre_name_old = self.view.genres_table.item(selected_row, 1).text()

        genre_data = {
            'genre_id': genre_id,
            'genre_name': genre_name_old
        }

        popup = EditGenrePopup(genre_data)

        def on_save_edit():
            data = popup.get_input_data()
            new_name = (data.get("genre_name") or "").strip()

            try:
                ok = self.popups_controller.edit_genre(genre_id, new_name)
                popup.accept()

                if ok:
                    self._log_tx(
                        action_type="UPDATE",
                        module="Genre",
                        target_table="genres",
                        target_record_id=genre_id,
                        target_label=new_name,
                        remarks=f"Updated genre: {genre_name_old} -> {new_name}",
                        status="Success"
                    )

                self.load_genres_table()

                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Genre updated successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="UPDATE",
                    module="Genre",
                    target_table="genres",
                    target_record_id=genre_id,
                    target_label=genre_name_old,
                    remarks=f"Failed to update genre: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass

        popup.save_btn.clicked.connect(on_save_edit)
        popup.exec()

    def open_delete_genre_popup(self):
        """Open confirmation dialog to delete selected genre"""
        selected_row = self.view.genres_table.currentRow()
        if selected_row < 0:
            return

        genre_id = int(self.view.genres_table.item(selected_row, 0).text())
        genre_name = self.view.genres_table.item(selected_row, 1).text()

        try:
            used_count = self.model.is_genre_in_use(genre_id)
        except Exception:
            used_count = 0

        if used_count and used_count > 0:
            try:
                self.view.show_warning(
                    "Restricted",
                    f"This genre is used by {used_count} book(s) and cannot be deleted. Reassign or archive those books first."
                )
            except Exception:
                pass
            return

        popup = ConfirmDeletePopup()

        if popup.exec():
            try:
                ok = self.popups_controller.delete_genre(genre_id)

                if ok:
                    self._log_tx(
                        action_type="ARCHIVE",
                        module="Genre",
                        target_table="genres",
                        target_record_id=genre_id,
                        target_label=genre_name,
                        remarks="Archived genre",
                        status="Success"
                    )

                self.load_genres_table()
                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass
                try:
                    app_signals.archive_data_changed.emit(True)
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Genre archived successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="ARCHIVE",
                    module="Genre",
                    target_table="genres",
                    target_record_id=genre_id,
                    target_label=genre_name,
                    remarks=f"Failed to archive genre: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass

    def open_add_shelf_popup(self):
        """Open popup dialog to add a new shelf mark"""
        popup = AddShelfMarkPopup()

        def on_save():
            data = popup.get_input_data()
            aisle = (data.get("aisle") or "").strip()
            section = (data.get("section") or "").strip()
            shelf = (data.get("shelf") or "").strip()
            label = f"Aisle {aisle} - Section {section} - Shelf {shelf}"

            try:
                ok = self.popups_controller.add_shelf_mark(aisle, section, shelf)
                popup.accept()

                if ok:
                    self._log_tx(
                        action_type="CREATE",
                        module="Shelf Mark",
                        target_table="shelf_marks",
                        target_record_id=None,
                        target_label=label,
                        remarks="Added new shelf mark",
                        status="Success"
                    )

                self.load_shelf_marks_table()

                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Shelf mark added successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="CREATE",
                    module="Shelf Mark",
                    target_table="shelf_marks",
                    target_record_id=None,
                    target_label=label,
                    remarks=f"Failed to add shelf mark: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass

        popup.save_btn.clicked.connect(on_save)
        popup.exec()

    def open_edit_shelf_popup(self):
        """Open popup dialog to edit selected shelf mark"""
        selected_row = self.view.shelf_marks_table.currentRow()
        if selected_row < 0:
            return

        shelf_id = int(self.view.shelf_marks_table.item(selected_row, 0).text())
        aisle_old = self.view.shelf_marks_table.item(selected_row, 1).text()
        section_old = self.view.shelf_marks_table.item(selected_row, 2).text()
        shelf_old = self.view.shelf_marks_table.item(selected_row, 3).text()

        shelf_data = {
            'id': shelf_id,
            'aisle': aisle_old,
            'section': section_old,
            'shelf': shelf_old
        }

        popup = EditShelfMarkPopup(shelf_data)

        def on_save_edit():
            data = popup.get_input_data()
            aisle_new = (data.get("aisle") or "").strip()
            section_new = (data.get("section") or "").strip()
            shelf_new = (data.get("shelf") or "").strip()

            old_label = f"Aisle {aisle_old} - Section {section_old} - Shelf {shelf_old}"
            new_label = f"Aisle {aisle_new} - Section {section_new} - Shelf {shelf_new}"

            try:
                ok = self.popups_controller.edit_shelf_mark(shelf_id, aisle_new, section_new, shelf_new)
                popup.accept()

                if ok:
                    self._log_tx(
                        action_type="UPDATE",
                        module="Shelf Mark",
                        target_table="shelf_marks",
                        target_record_id=shelf_id,
                        target_label=new_label,
                        remarks=f"Updated shelf mark: {old_label} -> {new_label}",
                        status="Success"
                    )

                self.load_shelf_marks_table()

                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Shelf mark updated successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="UPDATE",
                    module="Shelf Mark",
                    target_table="shelf_marks",
                    target_record_id=shelf_id,
                    target_label=old_label,
                    remarks=f"Failed to update shelf mark: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass

        popup.save_btn.clicked.connect(on_save_edit)
        popup.exec()

    def open_delete_shelf_popup(self):
        """Open confirmation dialog to delete selected shelf mark"""
        selected_row = self.view.shelf_marks_table.currentRow()
        if selected_row < 0:
            return

        shelf_id = int(self.view.shelf_marks_table.item(selected_row, 0).text())
        aisle = self.view.shelf_marks_table.item(selected_row, 1).text()
        section = self.view.shelf_marks_table.item(selected_row, 2).text()
        shelf = self.view.shelf_marks_table.item(selected_row, 3).text()
        label = f"Aisle {aisle} - Section {section} - Shelf {shelf}"

        try:
            used_count = self.model.is_shelf_mark_in_use(shelf_id)
        except Exception:
            used_count = 0

        if used_count and used_count > 0:
            try:
                self.view.show_warning(
                    "Restricted",
                    f"This shelf mark is used by {used_count} book(s) and cannot be deleted. Reassign or archive those books first."
                )
            except Exception:
                pass
            return

        popup = ConfirmDeletePopup()

        if popup.exec():
            try:
                ok = self.popups_controller.delete_shelf_mark(shelf_id)

                if ok:
                    self._log_tx(
                        action_type="ARCHIVE",
                        module="Shelf Mark",
                        target_table="shelf_marks",
                        target_record_id=shelf_id,
                        target_label=label,
                        remarks="Archived shelf mark",
                        status="Success"
                    )

                self.load_shelf_marks_table()
                try:
                    app_signals.book_data_changed.emit()
                except Exception:
                    pass
                try:
                    app_signals.archive_data_changed.emit(True)
                except Exception:
                    pass

                try:
                    self.view.show_information("Success", "Shelf mark archived successfully!")
                except Exception:
                    pass

            except Exception as e:
                self._log_tx(
                    action_type="ARCHIVE",
                    module="Shelf Mark",
                    target_table="shelf_marks",
                    target_record_id=shelf_id,
                    target_label=label,
                    remarks=f"Failed to archive shelf mark: {str(e)}",
                    status="Failed"
                )
                try:
                    self.view.show_warning("Error", str(e))
                except Exception:
                    pass