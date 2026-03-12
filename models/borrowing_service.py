from datetime import datetime, date, timedelta


class BorrowingService:
    def __init__(self, model):
        self.model = model

    def date_only(self, val):
        try:
            return self.model.date_only(val)
        except Exception:
            return ''

    def normalize_records(self, records):
        """Normalize raw borrow records for UI display."""
        normalized = []
        try:
            all_books = self.model.get_all_books() or []
            book_map = {str(b.get('book_id') or b.get('id') or ''): (b.get('title') or '') for b in all_books}
        except Exception:
            book_map = {}
        try:
            all_users = self.model.get_all_users() or []
            user_map = {str(u.get('user_id') or u.get('id') or ''): (u.get('name') or '') for u in all_users}
        except Exception:
            user_map = {}

        for r in records or []:
            nr = dict(r or {})
            nr['record_id'] = nr.get('record_id') or nr.get('id') or ''
            nr['user_id'] = nr.get('user_id') or ''
            nr['book_id'] = nr.get('book_id') or ''
            nr['title'] = (nr.get('title') or nr.get('book_title') or '').strip()
            if not nr['title'] or str(nr['title']).strip() == '-':
                bid = nr.get('book_id') or nr.get('bookId') or ''
                bid_str = str(bid) if bid is not None else ''
                title_from_map = book_map.get(bid_str)
                if title_from_map:
                    nr['title'] = title_from_map
                else:
                    try:
                        rec = self.model.get_record_by_id(nr.get('record_id'))
                        if rec and rec.get('title'):
                            nr['title'] = rec.get('title')
                        else:
                            nr['title'] = f"Book {bid_str}" if bid_str else 'Unknown Book'
                    except Exception:
                        nr['title'] = f"Book {bid_str}" if bid_str else 'Unknown Book'

            nr['id_display'] = nr.get('id_display') or nr.get('student_faculty_id') or nr.get('user_id') or ''
            nr['name'] = (nr.get('name') or '').strip()
            if not nr['name']:
                uid = str(nr.get('user_id') or '')
                name_from_map = user_map.get(uid)
                if name_from_map:
                    nr['name'] = name_from_map
                else:
                    nr['name'] = f"User {uid}" if uid else 'Unknown User'

            status = (nr.get('status') or 'borrowed').strip().lower()
            # delegate status and date normalization to model
            nr['borrow_date'] = self.model.date_only(nr.get('borrow_date') or '')
            nr['due_date'] = self.model.date_only(nr.get('due_date') or '')
            rd = nr.get('return_date')
            rd_str = self.model.date_only(rd) if rd is not None else ''
            nr['return_date'] = rd_str or None
            nr['status'] = self.model.compute_status(nr)

            normalized.append(nr)

        return normalized

    def process_imported_rows(self, parsed_rows):
        parsed = []
        title_counts = {}
        for r in parsed_rows or []:
            t = (r.get('Title') or r.get('title') or '').strip()
            if t:
                title_counts[t.lower()] = title_counts.get(t.lower(), 0) + 1

        for row in parsed_rows or []:
            try:
                def get_any(*keys):
                    for k in keys:
                        if k in row and row.get(k) is not None:
                            return row.get(k)
                    for k in row.keys():
                        if k and k.lower() in [x.lower() for x in keys]:
                            return row.get(k)
                    return ''

                id_val = get_any('ID', 'Id', 'id', 'student_faculty_id', 'student id')
                name = get_any('Name', 'name', 'full_name')
                title = get_any('Title', 'title', 'book_title')
                status = (get_any('Status', 'status') or 'borrowed')
                borrow_date = self.model.date_only(get_any('Borrow Date', 'borrow_date', 'borrowdate', 'borrow')) or date.today().isoformat()
                due_date = self.model.date_only(get_any('Due Date', 'due_date', 'duedate', 'due')) or (date.fromisoformat(borrow_date) + timedelta(days=14)).isoformat()

                parsed.append({
                    'id_val': id_val,
                    'name': name,
                    'title': title,
                    'status': status,
                    'borrow_date': borrow_date,
                    'due_date': due_date,
                    'raw_row': row,
                })
            except Exception:
                parsed.append({'id_val': None, 'name': None, 'title': None, 'status': None, 'borrow_date': None, 'due_date': None, 'raw_row': row})

        return {
            'parsed': parsed,
            'title_counts': title_counts,
            'imported': len(parsed_rows or []),
        }
