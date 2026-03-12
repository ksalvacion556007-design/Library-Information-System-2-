#models/student_faculty_repository_model.py

from models.student_repository_model import StudentRepositoryDB


class StudentFacultyRepositoryModel:
    def __init__(self):
        self._db = StudentRepositoryDB()

    def get_all_books(self):
        return self._db.get_all_books()

    def search_books(self, search_term, genre_id=None):
        return self._db.search_books(search_term, genre_id)

    def filter_books_by_genre(self, genre_id):
        return self._db.filter_books_by_genre(genre_id)

    def get_all_genres(self):
        return self._db.get_all_genres()
