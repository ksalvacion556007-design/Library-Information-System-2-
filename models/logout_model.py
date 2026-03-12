#models/logout_model.py


class LogoutModel:
    def __init__(self):
        pass

    def logout_user(self, user_id: int | None = None) -> bool:
        try:
            return True
        except Exception:
            return False
