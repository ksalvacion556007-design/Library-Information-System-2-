check try balance file:




p=r'c:\Users\Kath\PycharmProjects\PythonProject\controllers\librarian_Borrowing_controller.py'
with open(p,'r',encoding='utf-8') as f:
    lines=f.readlines()
stack=[]
for i,l in enumerate(lines,1):
    s=l.strip()
    if s.startswith('try:'):
        stack.append(('try',i))
    if s.startswith('except') or s.startswith('finally:'):
        if stack:
            stack.pop()
        else:
            print(f'Unmatched {s} at {i}')
# report remaining tries before line where def occurs
for t in stack[:20]:
    print('Unclosed try at line', t[1])
print('Total tries left:', len(stack))
