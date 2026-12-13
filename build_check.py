import subprocess, os, re

frontend_dir = r"D:\New folder (2)\Nsct test\frontend"

# Run tsc -b via cmd
result = subprocess.run(
    ["cmd", "/c", "cd", frontend_dir, "&&", "npx", "tsc", "-b"],
    capture_output=True, text=True, timeout=120
)
output = result.stdout + result.stderr
print("Exit code:", result.returncode)
print("Output length:", len(output))
if output:
    print("Output:", output[:500])
else:
    print("No output")

# Find error TS patterns
error_pattern = re.compile(r"error TS\d+")
errors = error_pattern.findall(output)
print(f"'error TS\\d+' count: {len(errors)}")
for e in errors[:10]:
    print("  ", e[:150])