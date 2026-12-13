import re, sys

base = r'D:\New folder (2)\Nsct test'
apps = ['users', 'prompts', 'syllabus', 'exams', 'analytics', 'chat', 'questions', 'universities', 'departments']

# Read the combined output
with open('all_tests.txt', 'r', encoding='utf-16') as f:
    c = f.read()

results = {}
for app in apps:
    pattern = rf'Ran (\d+) test.*?OK'
    m = re.search(pattern, c)
    if m:
        total = int(m.group(1))
        results[app] = {'total': total, 'passed': True}
    else:
        results[app] = {'total': 0, 'passed': False}

print('App test results:')
for app in sorted(results.keys()):
    r = results[app]
    print(f'  {app:12s}: total={r["total"]:2d}, passed={r["passed"]}')

grand_total = sum(r['total'] for r in results.values())
print(f'\\nGrand total: {grand_total}')