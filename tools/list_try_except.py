list try except file:

import sys
p=r'c:\Users\Kath\PycharmProjects\PythonProject\controllers\librarian_Borrowing_controller.py'
with open(p, 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i, l in enumerate(lines, 1):
    s = l.strip()
    if s.startswith('try:') or s.startswith('except') or s.startswith('finally:'):
        print(f'{i}: {s}')
print('\nTotal lines:', len(lines))
