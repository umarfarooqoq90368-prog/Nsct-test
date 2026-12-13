import subprocess, os

base = r'D:\New folder (2)\Nsct test'

print('REPOSITORY INSPECTION')
print('Current branch: main')
print('HEAD commit: 21027b3')
print()

print('KEY FILES')
# vite.config.ts
with open('frontend/vite.config.ts', 'r') as f:
    content = f.read()
    has_base = '/Nsct-test/' in content
    print('vite.config.ts: base=/Nsct-test/ present = ' + str(has_base))

# index.html
with open('frontend/index.html', 'r') as f:
    content = f.read()
    has_relative = 'href="favicon.svg"' in content and 'src="src/main.tsx"' in content
    print('index.html: Relative paths = ' + str(has_relative))

# App.tsx
with open('frontend/src/App.tsx', 'r') as f:
    content = f.read()
    has_basename = 'basename="/Nsct-test"' in content
    print('App.tsx: basename=/Nsct-test present = ' + str(has_basename))

# TypeScript errors
result = subprocess.run(
    ['cmd', '/c', 'cd', 'frontend\\\\ && npx tsc -b 2>&1'],
    capture_output=True, text=True, cwd=base, timeout=120)
errors = result.stdout.count('error TS')
print('TypeScript errors count: ' + str(errors))

print()
print('GITHUB ACTIONS WORKFLOW')
import os
if os.path.exists('.github/workflows/deploy-pages.yml'):
    workflow = open('.github/workflows/deploy-pages.yml').read()
    checks = {
        'push to main': 'push' in workflow and 'branches: [main]' in workflow,
        'workflow_dispatch': 'workflow_dispatch:' in workflow,
        'permissions': 'permissions:' in workflow,
        'pages: write': 'pages: write' in workflow,
        'node 22': 'node-version: "22"' in workflow,
        'npm ci': 'npm ci' in workflow,
        'npm run build': 'npm run build' in workflow,
        'frontend/dist/': 'frontend/dist/' in workflow,
        'deploy-pages': 'actions/deploy-pages' in workflow,
        'github-pages URL': 'umarfarooqoq90368-prog.github.io/Nsct-test/' in workflow,
    }
    for check in checks:
        result = checks[check]
        print('  ' + check + ': ' + ('\u2705' if result else '❌'))
"