#!/usr/bin/env python
import subprocess, sys, os, re

base = r"D:\New folder (2)\Nsct test"

apps = ['users', 'prompts', 'syllabus', 'exams', 'analytics', 'chat', 'questions', 'universities', 'departments']

print('=== Django Test Suite Results ===')
app_results = {}
grand_total = 0

for app in apps:
    result = subprocess.run(
        [sys.executable, 'manage.py', 'test', app, '--verbosity=2'],
        cwd=base,
        capture_output=True,
        timeout=120
    )
    output = result.stdout.decode('utf-8', errors='replace')
    
    # Try 'Ran X tests' pattern first
    m = re.search(r'Ran (\d+) test', output)
    total_tests = int(m.group(1)) if m else 0
    
    # Fall back to 'Found X test(s)' pattern
    if total_tests == 0:
        m2 = re.search(r'Found (\d+) test', output)
        total_tests = int(m2.group(1)) if m2 else 0
    
    # If still 0, count from 'OK' ending lines
    if total_tests == 0:
        total_tests = len(re.findall(r' OK\s', output))
    
    # Check result status
    has_fail = 'FAIL' in output
    has_err = 'ERROR' in output
    
    app_results[app] = {
        'total': total_tests,
        'passed': total_tests > 0 and not has_fail and not has_err,
        'has_errors': has_err,
        'has_failures': has_fail
    }
    grand_total += total_tests
    
    if app_results[app]['passed']:
        status_str = 'PASS'
    elif has_fail or has_err:
        status_str = 'WARN'
    else:
        status_str = 'CHECK'
    
    print(f'{app:12s}: total={total_tests:3d}, {status_str}')

print(f'Grand total: {grand_total} tests')