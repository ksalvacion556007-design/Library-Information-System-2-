#controllers/librarian_BookManagementPopUps_controller.py 

from models.librarian_book_model import LibrarianBookManagementModel


class BookManagementPopUpsController:
    def __init__(self, model: LibrarianBookManagementModel = None):

        self.model = model if model else LibrarianBookManagementModel()


    def add_book(self, title: str, author: str, genre_id: int,
                 shelf_mark_id: int, quantity: int) -> bool:

        if not title or not title.strip():
            raise ValueError("Book title cannot be empty")

        if not author or not author.strip():
            raise ValueError("Author name cannot be empty")

        if not genre_id:
            raise ValueError("Please select a genre")

        if not shelf_mark_id:
            raise ValueError("Please select a shelf location")

        if quantity < 1:
            raise ValueError("Quantity must be at least 1")

        try:
            return self.model.add_book(
                title.strip(),
                author.strip(),
                genre_id,
                shelf_mark_id,
                quantity
            )
        except Exception as e:
            raise Exception(f"Failed to add book: {str(e)}")

    def edit_book(self, book_id: int, title: str, author: str,
                  genre_id: int, shelf_mark_id: int, quantity: int) -> bool:

        if not book_id or book_id <= 0:
            raise ValueError("Invalid book ID")

        if not title or not title.strip():
            raise ValueError("Book title cannot be empty")

        if not author or not author.strip():
            raise ValueError("Author name cannot be empty")

        if not genre_id:
            raise ValueError("Please select a genre")

        if not shelf_mark_id:
            raise ValueError("Please select a shelf location")

        if quantity < 1:
            raise ValueError("Quantity must be at least 1")

        try:
            return self.model.edit_book(
                book_id,
                title.strip(),
                author.strip(),
                genre_id,
                shelf_mark_id,
                quantity
            )
        except Exception as e:
            raise Exception(f"Failed to edit book: {str(e)}")

    def delete_book(self, book_id: int) -> bool:
        if not book_id or book_id <= 0:
            raise ValueError("Invalid book ID")

        try:

            try:
                used_count = self.model.is_book_in_use(book_id)
            except Exception:
                used_count = 0

            if used_count and used_count > 0:
                raise ValueError("Book is referenced in borrowing records and cannot be deleted.")

            archived = False
            try:
                archived = self.model.archive_book(book_id)
            except Exception:
                archived = False
            if archived:
                return True

            return self.model.delete_book(book_id)
        except Exception as e:
            raise Exception(f"Failed to delete (archive) book: {str(e)}")

    def validate_book_data(self, title: str, author: str, genre_id: int,
                          shelf_mark_id: int, quantity: int) -> tuple[bool, str]:

        if not title or not title.strip():
            return (False, "Book title cannot be empty")

        if len(title.strip()) < 2:
            return (False, "Book title must be at least 2 characters")

        if len(title.strip()) > 255:
            return (False, "Book title is too long (max 255 characters)")

        if not author or not author.strip():
            return (False, "Author name cannot be empty")

        if len(author.strip()) < 2:
            return (False, "Author name must be at least 2 characters")

        if len(author.strip()) > 255:
            return (False, "Author name is too long (max 255 characters)")

        if not genre_id:
            return (False, "Please select a genre")

        if not shelf_mark_id:
            return (False, "Please select a shelf location")

        if quantity < 1:
            return (False, "Quantity must be at least 1")

        if quantity > 9999:
            return (False, "Quantity is too large (max 9999)")

        return (True, "")