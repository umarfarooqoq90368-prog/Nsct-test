import subprocess, os, re, sys

base = r"D:\New folder (2)\Nsct test"
frontend_dir = os.path.join(base, "frontend")

print("=" * 60)
print("TYPESCRIPT ERROR INVESTIGATION")
print("=" * 60)

# 1. Check the TypeScript error output files
print("\n1. TypeScript check files:")
for f in ["ts_output.txt", "tscheck.txt", "ts_out.txt"]:
    fp = os.path.join(frontend_dir, f)
    if os.path.exists(fp):
        with open(fp, "r") as fh:
            content = fh.read()
        errors = re.findall(r"error TS\d+", content)
        print(f"   {f}: {len(errors)} error references")
    else:
        print(f"   {f}: NOT FOUND")

# 2. Run live tsc -b
print("\n2. Live npx tsc -b:")
result = subprocess.run(
    ["cmd", "/c", "cd \"" + frontend_dir + "\" && npx tsc -b 2>&1"],
    capture_output=True, text=True, timeout=120
)
print(f"   Exit code: {result.returncode}")
print(f"   stdout length: {len(result.stdout)}")
print(f"   stderr length: {len(result.stderr)}")
# Find all error TS lines
all_output = result.stdout + result.stderr
error_pattern = re.compile(r"error TS\d+")
errors_found = error_pattern.findall(all_output)
print(f"   'error TS\\d+' count: {len(errors_found)}")
# Show the actual error messages
ts_error_messages = re.findall(r"([^\n]{0,100}error TS\d+[^\n]{0,100})", all_output)
# Deduplicate
seen = set()
unique_errors = []
for err in ts_error_messages:
    if err not in seen:
        seen.add(err)
        unique_errors.append(err)
print(f"   Unique error messages: {len(unique_errors)}")
for err in unique_errors[:15]:
    print(f"     {err[:120]}")
if len(unique_errors) > 15:
    print(f"     ... and {len(unique_errors) - 15} more")

# 3. Check the actual source files for TS errors
print("\n3. Source file inspection:")
ts_files = [
    "src/pages/ai-tutor/AITutor.tsx",
    "src/pages/analytics/AnalyticsPage.tsx"
]
for ts_file in ts_files:
    fpath = os.path.join(frontend_dir, ts_file)
    if os.path.exists(fpath):
        with open(fpath, "r", errors="replace") as f:
            content = f.read()
        print(f"   {ts_file}: {len(content)} characters")
        # Show lines around TS1005 and TS17002
        lines = content.split("\n")
        print(f"     Sample lines:")
        for i, line in enumerate(lines, 1):
            if any(kw in line for kw in ["TS1005", "TS17002", "error", "Class component", "JSX"]):
                print(f"       Line {i}: {line[:150]}")
            if i > 300 and any(kw in line for kw in ["TS1005", "TS17002"]):
                print(f"       Line {i}: {line[:150]}")
        # Limit output
        if i > 300:
            print(f"       ... (showing first 300 lines only)")
            break