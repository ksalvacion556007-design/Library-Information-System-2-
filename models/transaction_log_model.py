#models/transaction_log_model.py

from database.connection import get_connection
import traceback
from utils.app_signals import app_signals


def insert_transaction(action_type, module, user_id, target_label, remarks,
                       status='Success', actor_role=None, target_table=None, target_record_id=None):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        q = (
            "INSERT INTO transaction_logs "
            "(transaction_datetime, action_type, module, actor_user_id, actor_role, "
            "target_table, target_record_id, target_label, status, remarks) "
            "VALUES (CURRENT_TIMESTAMP(), %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        )

        cur.execute(q, (
            action_type,
            module,
            user_id,
            actor_role,
            target_table,
            target_record_id,
            target_label,
            status,
            remarks
        ))

        conn.commit()

        try:
            app_signals.transaction_logged.emit(True)
        except Exception:
            pass

        return True
    except Exception:
        return False
    finally:
        if conn:
            conn.close()

def select_transactions_librarian(fd=None, td=None, limit=500, offset=0,
                                  actor_role="librarian",
                                  target_tables=None,
                                  modules=None):
        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)

            target_tables = target_tables or []
            modules = modules or []

            params = []
            where_parts = []

            q = (
                "SELECT "
                "tl.transaction_datetime, tl.action_type, tl.module, tl.actor_role, "
                "tl.target_table, tl.target_record_id, tl.target_label, tl.status, tl.remarks, "
                "tl.actor_user_id, "    
                "u.name AS performer_name, u.role AS performer_role "
                "FROM transaction_logs tl "
                "LEFT JOIN users u ON tl.actor_user_id = u.id "
            )

            if actor_role:
                where_parts.append("LOWER(COALESCE(tl.actor_role,'')) = LOWER(%s)")
                params.append(actor_role)

            if fd and td:
                where_parts.append("DATE(tl.transaction_datetime) BETWEEN %s AND %s")
                params.extend([fd, td])

            or_parts = []
            if target_tables:
                or_parts.append(
                    "LOWER(COALESCE(tl.target_table,'')) IN (" + ",".join(["%s"] * len(target_tables)) + ")"
                )
                params.extend([t.lower() for t in target_tables])

            if modules:
                or_parts.append(
                    "LOWER(COALESCE(tl.module,'')) IN (" + ",".join(["%s"] * len(modules)) + ")"
                )
                params.extend([m.lower() for m in modules])

            if or_parts:
                where_parts.append("(" + " OR ".join(or_parts) + ")")

            if where_parts:
                q += " WHERE " + " AND ".join(where_parts)

            q += " ORDER BY tl.transaction_datetime DESC LIMIT %s OFFSET %s"
            params.extend([int(limit or 500), int(offset or 0)])

            cur.execute(q, tuple(params))
            rows = cur.fetchall() or []
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write(f"\nselect_transactions_librarian fetched {len(rows)} rows for fd={fd} td={td} limit={limit} offset={offset}\n")
            except Exception:
                pass
            return rows
        except Exception:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write("\nFailed select_transactions_librarian:\n")
                    _f.write(traceback.format_exc())
            except Exception:
                pass
            return []
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass


def count_transactions_librarian(fd=None, td=None, actor_role=None,
                                 target_tables=None, modules=None):
        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            target_tables = target_tables or []
            modules = modules or []

            params = []
            where_parts = []

            q = "SELECT COUNT(*) FROM transaction_logs tl "

            if actor_role:
                where_parts.append("LOWER(COALESCE(tl.actor_role,'')) = LOWER(%s)")
                params.append(actor_role)

            if fd and td:
                where_parts.append("DATE(tl.transaction_datetime) BETWEEN %s AND %s")
                params.extend([fd, td])

            or_parts = []
            if target_tables:
                placeholders = ",".join(["%s"] * len(target_tables))
                or_parts.append(f"LOWER(COALESCE(tl.target_table,'')) IN ({placeholders})")
                params.extend([t.lower() for t in target_tables])

            if modules:
                placeholders = ",".join(["%s"] * len(modules))
                or_parts.append(f"LOWER(COALESCE(tl.module,'')) IN ({placeholders})")
                params.extend([m.lower() for m in modules])

            if or_parts:
                where_parts.append("(" + " OR ".join(or_parts) + ")")

            if where_parts:
                q += " WHERE " + " AND ".join(where_parts) + " "

            cur.execute(q, tuple(params))
            row = cur.fetchone()
            return int(row[0]) if row else 0
        except Exception:
            try:
                with open('error_log.txt', 'a', encoding='utf-8') as _f:
                    _f.write("\nFailed count_transactions_librarian:\n")
                    _f.write(traceback.format_exc())
            except Exception:
                pass
            return 0
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass


ADMIN_ACCOUNT_MODULES = (
    'admin', 'librarian', 'student', 'faculty', 'user', 'users',
    'accounts', 'account', 'staff', 'self-registration'
)

ADMIN_ACCOUNT_ACTIONS = (
    'create', 'update', 'archive', 'delete', 'restore'
)


def select_transactions(fd=None, td=None, limit=500, offset=0):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        params = []
        where_parts = []

        q = (
            "SELECT tl.transaction_datetime, tl.action_type, tl.module, tl.actor_role, "
            "tl.target_table, tl.target_record_id, tl.target_label, tl.status, tl.remarks, "
            "tl.actor_user_id, "
            "u.name AS performer_name, u.role AS performer_role "
            "FROM transaction_logs tl "
            "LEFT JOIN users u ON tl.actor_user_id = u.id "
        )

        module_placeholders = ",".join(["%s"] * len(ADMIN_ACCOUNT_MODULES))
        action_placeholders = ",".join(["%s"] * len(ADMIN_ACCOUNT_ACTIONS))

        where_parts.append(
            f"LOWER(TRIM(COALESCE(tl.module,''))) IN ({module_placeholders})"
        )
        params.extend([m.lower() for m in ADMIN_ACCOUNT_MODULES])

        where_parts.append(
            f"LOWER(TRIM(COALESCE(tl.action_type,''))) IN ({action_placeholders})"
        )
        params.extend([a.lower() for a in ADMIN_ACCOUNT_ACTIONS])

        if fd and td:
            where_parts.append("DATE(tl.transaction_datetime) BETWEEN %s AND %s")
            params.extend([fd, td])

        if where_parts:
            q += " WHERE " + " AND ".join(where_parts)

        q += " ORDER BY tl.transaction_datetime DESC LIMIT %s OFFSET %s"
        params.extend([int(limit or 500), int(offset or 0)])

        try:
            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                _f.write(f"\n[select_transactions DEBUG] SQL: {q}\nPARAMS: {params}\n")
        except Exception:
            pass
        cur.execute(q, tuple(params))
        return cur.fetchall() or []

    except Exception:
        return []
    finally:
        if conn:
            conn.close()


def count_transactions(fd=None, td=None):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        params = []
        where_parts = []

        q = "SELECT COUNT(*) FROM transaction_logs tl "

        module_placeholders = ",".join(["%s"] * len(ADMIN_ACCOUNT_MODULES))
        action_placeholders = ",".join(["%s"] * len(ADMIN_ACCOUNT_ACTIONS))

        where_parts.append(
            f"LOWER(TRIM(COALESCE(tl.module,''))) IN ({module_placeholders})"
        )
        params.extend([m.lower() for m in ADMIN_ACCOUNT_MODULES])

        where_parts.append(
            f"LOWER(TRIM(COALESCE(tl.action_type,''))) IN ({action_placeholders})"
        )
        params.extend([a.lower() for a in ADMIN_ACCOUNT_ACTIONS])

        if fd and td:
            where_parts.append("DATE(tl.transaction_datetime) BETWEEN %s AND %s")
            params.extend([fd, td])

        if where_parts:
            q += " WHERE " + " AND ".join(where_parts)

        try:
            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                _f.write(f"\n[count_transactions DEBUG] SQL: {q}\nPARAMS: {params}\n")
        except Exception:
            pass
        cur.execute(q, tuple(params))
        row = cur.fetchone()
        return int(row[0]) if row else 0

    except Exception:
        return 0
    finally:
        if conn:
            conn.close()