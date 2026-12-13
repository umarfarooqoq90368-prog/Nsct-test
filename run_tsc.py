import subprocess, os, re

frontend_dir = r"D:\New folder (2)\Nsct test\frontend"

# Run tsc -b and capture output
result = subprocess.run(
    ["cmd", "/c", "cd \"" + frontend_dir + "\" && npx tsc -b"],
    capture_output=True, text=True, timeout=120
)
output = result.stdout + result.stderr

# Find all error TS lines
errors = re.findall(r'([^\n]*error TS\d+[^\n]*)', output)
print(f'tsc -b found {len(errors)} errors')
for e in errors[:20]:
    print('  ', e.strip())

if len(errors) > 20:
    print(f'  ... and {len(errors) - 20} more')

# Also check the pre-existing error files
print()
print('Pre-existing error file checks:')
for f in ['ts_output.txt', 'tscheck.txt', 'ts_out.txt']:
    fp = os.path.join(frontend_dir, f)
    if os.path.exists(fp):
        with open(fp, 'r') as fh:
            content = fh.read()
        ts_errors = re.findall(r'error TS\d+', content)
        print(f'  {f}: {len(ts_errors)} error references')