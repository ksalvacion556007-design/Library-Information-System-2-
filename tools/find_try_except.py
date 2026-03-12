from pathlib import Path
p = Path('views/admin_dashboard_view.py')
s = p.read_text()
for i, l in enumerate(s.splitlines(), 1):
    t = l.strip()
    if t.startswith('try:') or t.startswith('except') or t.startswith('finally:'):
        print(i, t)
