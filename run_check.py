import subprocess, os

base = r'D:\New folder (2)\Nsct test'
frontend = os.path.join(base, 'frontend')

print('=' * 60)
print('PHASE 1: Inspecting repository and running TypeScript check')
print('=' * 60)

# Check git status
result = subprocess.run(['git', 'status'], capture_output=True, text=True, cwd=base)
print('\n--- GIT STATUS ---')
print(result.stdout)

# Check git log
result = subprocess.run(['git', 'log', '--oneline', '-5'], capture_output=True, text=True, cwd=base)
print('\n--- GIT LOG (last 5) ---')
print(result.stdout)

# Run npx tsc -b in frontend
print('\n--- RUNNING npx tsc -b IN FRONTEND ---')
result = subprocess.run(
    ['cmd', '/c', 'cd', frontend + ' && npx tsc -b 2>&1'],
    capture_output=True, text=True, timeout=120
)
print('STDOUT:')
print(result.stdout)
print('STDERR (last 500 chars):')
print(result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)
print('EXIT CODE:', result.returncode)

# Check package.json scripts
print('\n--- PACKAGE.JSON BUILD SCRIPT ---')
with open(os.path.join(frontend, 'package.json'), 'r') as f:
    import json
    pkg = json.load(f)
    print('Build script:', pkg.get('scripts', {}).get('build', 'N/A'))

# Check if dist exists
print('\n--- DIST EXISTENCE CHECK ---')
dist_path = os.path.join(frontend, 'dist')
print('dist exists:', os.path.exists(dist_path))

# Check AITutor.tsx for the specific errors
print('\n--- AITUTOR.tsx AROUND ERROR LINES ---')
with open(os.path.join(frontend, 'src', 'pages', 'ai-tutor', 'AITutor.tsx'), 'r') as f:
    lines = f.readlines()
    for i in range(265, 330):  # around lines 272, 295, 326
        if i < len(lines):
            marker = '>>>' if i in [271, 294, 325] else '   '
            print(f'{marker} Line {i+1}: {lines[i].rstrip()}')

# Check AnalyticsPage.tsx too
print('\n--- ANALYTICSPAGE.tsx ---')
analytics_path = os.path.join(frontend, 'src', 'pages', 'analytics', 'AnalyticsPage.tsx')
if os.path.exists(analytics_path):
    with open(analytics_path, 'r') as f:
        lines = f.readlines()
        for i in range(len(lines)):
            if 'Card' in lines[i] and ('Body' in lines[i] or 'body' in lines[i]):
                marker = '>>>' if i in [255, 260, 265] else '   '
                print(f'{marker} Line {i+1}: {lines[i].rstrip()}')
else:
    print('AnalyticsPage.tsx not found')

print('\n' + '=' * 60)
print('PHASE 1 COMPLETE')
print('=' * 60)