#models/librarian_classification_model.py

import models.classification_model as classification_db


class LibrarianClassificationModel:
    def __init__(self):
        pass

    def get_all_genres(self):
        """Get all genres from genres table (alias to genre_name if column is named differently)."""
        return classification_db.get_all_genres()

    def add_genre(self, genre_name):
        """Add a new genre to genres table"""
        return classification_db.add_genre(genre_name)

    def edit_genre(self, genre_id, genre_name):
        """Update an existing genre in genres table"""
        return classification_db.edit_genre(genre_id, genre_name)

    def delete_genre(self, genre_id):
        """Delete a genre from genres table"""
        return classification_db.delete_genre(genre_id)

    def is_genre_in_use(self, genre_id) -> int:
        """Return number of books using the given genre (0 means safe to delete)."""
        try:
            return int(classification_db.count_books_by_genre(genre_id) or 0)
        except Exception:
            return 0

    def get_all_shelf_marks(self):
        """Get all shelf marks from shelf_marks table"""
        return classification_db.get_all_shelf_marks()

    def add_shelf_mark(self, aisle, section, shelf):
        """Add a new shelf mark to shelf_marks table"""
        return classification_db.add_shelf_mark(aisle, section, shelf)

    def edit_shelf_mark(self, shelf_id, aisle, section, shelf):
        """Update an existing shelf mark in shelf_marks table"""
        return classification_db.edit_shelf_mark(shelf_id, aisle, section, shelf)

    def delete_shelf_mark(self, shelf_id):
        """Delete a shelf mark from shelf_marks table"""
        return classification_db.delete_shelf_mark(shelf_id)

    def is_shelf_mark_in_use(self, shelf_id) -> int:
        """Return number of books using the given shelf mark (0 means safe to delete)."""
        try:
            return int(classification_db.count_books_by_shelf_mark(shelf_id) or 0)
        except Exception:
            return 0