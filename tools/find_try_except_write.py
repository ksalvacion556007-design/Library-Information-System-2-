from pathlib import Path
p = Path('views/admin_dashboard_view.py')
s = p.read_text()
out = []
for i, l in enumerate(s.splitlines(), 1):
    t = l.strip()
    if t.startswith('try:') or t.startswith('except') or t.startswith('finally:'):
        out.append(f"{i}: {t}")
Path('tools/tmp_try.txt').write_text('\n'.join(out))
print('done')
