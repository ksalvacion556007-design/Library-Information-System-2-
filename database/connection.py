import mysql.connector
import traceback


def get_connection():
    """Return a new MySQL connection using project defaults.

    Centralized so all models import from here.
    """
    # Short timeout so GUI doesn't hang indefinitely when MySQL is down
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="lib_sys_db",
            connection_timeout=3
        )
    except Exception as e:
        tb = traceback.format_exc()
        try:
            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                _f.write('\n=== DB CONNECTION ERROR ===\n')
                _f.write(tb)
        except Exception:
            pass

        raise RuntimeError(
            "Unable to connect to MySQL server on 'localhost:3306'.\n"
            "Please ensure MySQL is running and the credentials in database/connection.py are correct.\n"
            f"Underlying error: {e}"
        )
