"""CSV utility helpers: read/write simple CSV files.

This module provides minimal CSV read/write helpers used by controllers
and import/export utilities. Keep functions small and IO-focused.
"""

import csv
import os
import tempfile
import shutil


def write_csv(filepath, records, fieldnames, encoding='utf-8'):
    """Write a list of dict records to CSV using provided fieldnames.

    Attempts to write to `filepath`. If a PermissionError occurs, will try to
    write to the user's Desktop as a fallback. Returns the path that was
    actually written to on success. Raises the original exception on failure.
    """
    def _write_to(path):
        # ensure parent directory exists
        parent = os.path.dirname(path) or os.getcwd()
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)

        # if file exists and not writable, try to make it writable
        if os.path.exists(path) and not os.access(path, os.W_OK):
            try:
                os.chmod(path, 0o666)
            except Exception:
                pass

        # write to a temp file first then atomically move into place
        dir_for_tmp = parent if os.access(parent, os.W_OK) else None
        if dir_for_tmp:
            fd, tmp_path = tempfile.mkstemp(dir=dir_for_tmp, prefix='.tmp_csv_')
            os.close(fd)
        else:
            tmp_path = tempfile.mktemp()

        try:
            with open(tmp_path, 'w', newline='', encoding=encoding) as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in records:
                    row = {k: (r.get(k) or '') for k in fieldnames}
                    writer.writerow(row)
            # move temp into final destination
            shutil.move(tmp_path, path)
            return path
        finally:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass

    try:
        return _write_to(filepath)
    except PermissionError as e:
        # attempt fallback to Desktop
        try:
            desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
            if not os.path.isdir(desktop):
                raise
            fallback = os.path.join(desktop, os.path.basename(filepath))
            written = _write_to(fallback)
            return written
        except Exception:
            # re-raise original permission error for upstream handling
            raise e


def read_csv(filepath):
    """Read CSV and return list of rows as dicts.

    This performs only file parsing and returns raw rows. Business rules
    and persistence are handled elsewhere.
    """
    rows = []
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows
