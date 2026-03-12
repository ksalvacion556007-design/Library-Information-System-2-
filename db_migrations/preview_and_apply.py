"""
Preview and optionally apply file - DB changes:
- Show orphaned borrow_records (borrow_records.user_id without users.id)
- Show count of users missing student_faculty_id
- Optionally backfill student_faculty_id with prefix (default: USER-)
- Optionally add FK constraint borrow_records.user_id -> users.id

Usage:
    python db_migrations/preview_and_apply.py

This script will prompt before making any changes.
Make a DB backup before applying.
"""

import mysql.connector
import sys

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'lib_sys_db',
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


def show_orphans(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM borrow_records br LEFT JOIN users u ON br.user_id = u.id WHERE u.id IS NULL")
    cnt = cur.fetchone()[0]
    print(f"Orphaned borrow_records (user missing in users): {cnt}")
    if cnt > 0:
        cur.execute("SELECT br.id, br.user_id FROM borrow_records br LEFT JOIN users u ON br.user_id = u.id WHERE u.id IS NULL LIMIT 50")
        rows = cur.fetchall()
        print("Sample orphan rows (id, user_id):")
        for r in rows:
            print(r)
    cur.close()
    return cnt


def show_missing_student_ids(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = ''")
    cnt = cur.fetchone()[0]
    print(f"Users missing student_faculty_id: {cnt}")
    if cnt > 0:
        cur.execute("SELECT id, email, role FROM users WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = '' LIMIT 50")
        for r in cur.fetchall():
            print(r)
    cur.close()
    return cnt


def backfill_student_ids(conn, prefix='USER-'):
    cur = conn.cursor()
    cur.execute("UPDATE users SET student_faculty_id = CONCAT(%s, id) WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = ''", (prefix,))
    affected = cur.rowcount
    conn.commit()
    cur.close()
    return affected


def check_existing_fk(conn):
    cur = conn.cursor()
    query = ("SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS tc "
             "JOIN information_schema.KEY_COLUMN_USAGE kcu "
             "ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME "
             "WHERE tc.TABLE_SCHEMA = %s AND tc.TABLE_NAME = 'borrow_records' "
             "AND tc.CONSTRAINT_TYPE = 'FOREIGN KEY' AND kcu.COLUMN_NAME = 'user_id'")
    cur.execute(query, (DB_CONFIG['database'],))
    cnt = cur.fetchone()[0]
    cur.close()
    return cnt > 0


def add_fk(conn):
    cur = conn.cursor()
    try:
        cur.execute("ALTER TABLE borrow_records ADD CONSTRAINT fk_borrow_user FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE RESTRICT")
        conn.commit()
        print("Foreign key fk_borrow_user created.")
    except Exception as e:
        conn.rollback()
        print("Failed to create FK:", e)
    finally:
        cur.close()


def main():
    print("Using DB config:", DB_CONFIG)
    try:
        conn = get_conn()
    except Exception as e:
        print("Failed to connect to DB:", e)
        sys.exit(1)

    try:
        orphan_count = show_orphans(conn)
        missing_count = show_missing_student_ids(conn)

        if orphan_count > 0:
            print('\nCannot safely add FK until orphaned borrow_records are resolved. Please investigate.\n')

        if missing_count > 0:
            ans = input('\nBackfill missing student_faculty_id with prefix? (y/N): ').strip().lower()
            if ans == 'y':
                prefix = input('Prefix to use (default USER-): ').strip() or 'USER-'
                affected = backfill_student_ids(conn, prefix)
                print(f'Backfilled {affected} users.')
                missing_count = show_missing_student_ids(conn)

        if orphan_count == 0:
            if check_existing_fk(conn):
                print('\nA foreign key on borrow_records.user_id already exists. Skipping add FK.')
            else:
                ans = input('\nAdd foreign key borrow_records.user_id -> users.id now? (y/N): ').strip().lower()
                if ans == 'y':
                    add_fk(conn)

    finally:
        conn.close()


if __name__ == '__main__':
    main()
