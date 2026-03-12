"""
Non-interactive file -  preview: prints counts of orphan borrow_records and users missing student_faculty_id.
Safe to run in CI or automated environments.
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


def run_checks():
    try:
        conn = get_conn()
    except Exception as e:
        print('ERROR: failed to connect to DB:', e)
        sys.exit(2)

    cur = conn.cursor()
    # orphan check
    cur.execute("SELECT COUNT(*) FROM borrow_records br LEFT JOIN users u ON br.user_id = u.id WHERE u.id IS NULL")
    orphan_cnt = cur.fetchone()[0]
    print(f"orphan_borrow_records={orphan_cnt}")

    # missing student_faculty_id
    cur.execute("SELECT COUNT(*) FROM users WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = ''")
    missing_cnt = cur.fetchone()[0]
    print(f"users_missing_student_faculty_id={missing_cnt}")

    # show small samples
    if orphan_cnt > 0:
        cur.execute("SELECT br.id, br.user_id FROM borrow_records br LEFT JOIN users u ON br.user_id = u.id WHERE u.id IS NULL LIMIT 20")
        print('sample_orphans:')
        for r in cur.fetchall():
            print(r)

    if missing_cnt > 0:
        cur.execute("SELECT id, email, role FROM users WHERE student_faculty_id IS NULL OR TRIM(student_faculty_id) = '' LIMIT 20")
        print('sample_missing_student_ids:')
        for r in cur.fetchall():
            print(r)

    cur.close()
    conn.close()


if __name__ == '__main__':
    run_checks()
