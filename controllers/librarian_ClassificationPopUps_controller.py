#controllers/librarian_ClassificationPopUps_controller.py

from models.librarian_classification_model import LibrarianClassificationModel

class ClassificationPopUpsController:
    def __init__(self, model: LibrarianClassificationModel = None):
        self.model = model if model else LibrarianClassificationModel()

    def add_genre(self, genre_name: str) -> bool:

        if not genre_name or not genre_name.strip():
            raise ValueError("Genre name cannot be empty")

        try:
            return self.model.add_genre(genre_name.strip())
        except Exception as e:
            raise Exception(f"Failed to add genre: {str(e)}")

    def edit_genre(self, genre_id: int, genre_name: str) -> bool:

        if not genre_id or genre_id <= 0:
            raise ValueError("Invalid genre ID")

        if not genre_name or not genre_name.strip():
            raise ValueError("Genre name cannot be empty")

        try:
            return self.model.edit_genre(genre_id, genre_name.strip())
        except Exception as e:
            raise Exception(f"Failed to edit genre: {str(e)}")

    def delete_genre(self, genre_id: int) -> bool:

        if not genre_id or genre_id <= 0:
            raise ValueError("Invalid genre ID")

        try:
            return self.model.delete_genre(genre_id)
        except Exception as e:
            raise Exception(f"Failed to delete genre: {str(e)}")


    def add_shelf_mark(self, aisle: str, section: str, shelf: str) -> bool:

        if not aisle or not aisle.strip():
            raise ValueError("Aisle cannot be empty")

        if not section or not section.strip():
            raise ValueError("Section cannot be empty")

        if not shelf or not shelf.strip():
            raise ValueError("Shelf cannot be empty")

        try:
            return self.model.add_shelf_mark(
                aisle.strip(),
                section.strip(),
                shelf.strip()
            )
        except Exception as e:
            raise Exception(f"Failed to add shelf mark: {str(e)}")

    def edit_shelf_mark(self, shelf_id: int, aisle: str, section: str, shelf: str) -> bool:

        if not shelf_id or shelf_id <= 0:
            raise ValueError("Invalid shelf mark ID")

        if not aisle or not aisle.strip():
            raise ValueError("Aisle cannot be empty")

        if not section or not section.strip():
            raise ValueError("Section cannot be empty")

        if not shelf or not shelf.strip():
            raise ValueError("Shelf cannot be empty")

        try:
            return self.model.edit_shelf_mark(
                shelf_id,
                aisle.strip(),
                section.strip(),
                shelf.strip()
            )
        except Exception as e:
            raise Exception(f"Failed to edit shelf mark: {str(e)}")

    def delete_shelf_mark(self, shelf_id: int) -> bool:

        if not shelf_id or shelf_id <= 0:
            raise ValueError("Invalid shelf mark ID")

        try:
            return self.model.delete_shelf_mark(shelf_id)
        except Exception as e:
            raise Exception(f"Failed to delete shelf mark: {str(e)}")

    def validate_genre_name(self, genre_name: str) -> tuple[bool, str]:

        if not genre_name or not genre_name.strip():
            return (False, "Genre name cannot be empty")

        if len(genre_name.strip()) < 2:
            return (False, "Genre name must be at least 2 characters")

        if len(genre_name.strip()) > 100:
            return (False, "Genre name is too long (max 100 characters)")

        return (True, "")

    def validate_shelf_mark(self, aisle: str, section: str, shelf: str) -> tuple[bool, str]:

        if not aisle or not aisle.strip():
            return (False, "Aisle cannot be empty")

        if not section or not section.strip():
            return (False, "Section cannot be empty")

        if not shelf or not shelf.strip():
            return (False, "Shelf cannot be empty")

        return (True, "")