"""
Apply backfill file -  for users.student_faculty_id using default prefix 'USER-'.
This script is idempotent and prints how many rows were updated.
Run: python db_migrations/apply_backfill.py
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


def apply_backfill(prefix='USER-'):
    try:
        conn = get_conn()
    except Exception as e:
        print('ERROR: failed to connect to DB:', e)
        sys.exit(2)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = ''")
    before = cur.fetchone()[0]
    if before == 0:
        print('No users to backfill.')
        cur.close()
        conn.close()
        return 0
    cur.execute("UPDATE users SET student_faculty_id = CONCAT(%s, id) WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = ''", (prefix,))
    affected = cur.rowcount
    conn.commit()
    print(f'Backfilled {affected} users (prefix={prefix}).')
    cur.close()
    conn.close()
    return affected

if __name__ == '__main__':
    p = 'USER-'
    if len(sys.argv) > 1:
        p = sys.argv[1]
    apply_backfill(p)
