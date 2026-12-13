import subprocess, os

frontend_dir = r"D:\New folder (2)\Nsct test\frontend"

result = subprocess.run(
    ["cmd", "/c", "cd \"" + frontend_dir + "\" && npx tsc -b 2>&1"],
    capture_output=True, text=True, timeout=120
)
output = result.stdout + result.stderr

# Find all error TS lines
import re
errors = re.findall(r'error TS\d+', output)
print(f"Total 'error TS\\d+' occurrences: {len(errors)}")

# Show unique error messages
error_messages = re.findall(r'([^\n]*error TS\d+[^\n]*)', output)
seen = set()
unique = []
for e in error_messages:
    if e.strip() not in seen:
        seen.add(e.strip())
        unique.append(e.strip())

print(f"Unique error messages: {len(unique)}")
for u in unique:
    print(f"  {u[:150]}")

# Also check the check files
for f in ["ts_output.txt", "tscheck.txt", "ts_out.txt"]:
    fp = os.path.join(frontend_dir, f)
    if os.path.exists(fp):
        with open(fp, "r") as fh:
            content = fh.read()
        ts_errors = re.findall(r"error TS\d+", content)
        print(f"{f}: {len(ts_errors)} error references")