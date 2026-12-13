#!/usr/bin/env python
import subprocess, sys, os, re

base = r"D:\New folder (2)\Nsct test"
apps = ['users', 'prompts', 'syllabus', 'exams', 'analytics', 'chat', 'questions', 'universities', 'departments']

results = {}

for app in apps:
    result = subprocess.run(
        [sys.executable, 'manage.py', 'test', app, '--verbosity=2'],
        cwd=base,
        capture_output=True,
        timeout=120
    )
    output = result.stdout.decode('utf-16', errors='replace') + result.stderr.decode('utf-16', errors='replace') if result.stderr else result.stdout.decode('utf-16', errors='replace')
    
    # Find total tests
    m = re.search(r'Ran (\d+) test', output)
    total = int(m.group(1)) if m else 0
    
    # Check for OK at end
    ok = 'OK' in output
    
    # Check for FAIL or ERROR
    has_fail = 'FAIL' in output
    has_error = 'ERROR' in output
    
    results[app] = {
        'total': total,
        'ok': ok,
        'has_fail': has_fail,
        'has_error': has_error,
    }
    print(f"{app:12s}: total={total:2d}, ok={ok}, fail={has_fail}, err={has_error}")

print("\n--- Summary ---")
grand_total = sum(r['total'] for r in results.values())
print(f"Grand total: {grand_total}")