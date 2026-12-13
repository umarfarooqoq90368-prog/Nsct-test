#!/usr/bin/env python
import subprocess, sys, os, re

base = r"D:\New folder (2)\Nsct test"
app = 'users'

result = subprocess.run(
    [sys.executable, 'manage.py', 'test', app, '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)

output_bytes = result.stdout  # This is already bytes
# Decode with utf-16, replacing errors
output = output_bytes.decode('utf-16', errors='replace')

print(f"Output length: {len(output)}")

# Try different patterns
m1 = re.search(r'Ran (\d+) test', output)
m2 = re.search(r'Ran (\d+) Tests', output)

print(f"Ran pattern (test): {m1}")
print(f"Ran pattern (Tests): {m2}")

# Check for OK
print(f"'OK' in output: {'OK' in output}")

# Count . ok
oks = re.findall(r'\. ok', output)
print(f". ok count: {len(oks)}")
if oks:
    for o in oks[:5]:
        print(f"  ok: {o}")

# Look for the summary line - find lines with 'test' in them
lines = output.split('\n')
for i, line in enumerate(lines[-10:], len(lines)-10):
    print(f"Line {i}: {line[:100]}")