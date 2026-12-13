import subprocess, os, sys

frontend_dir = r"D:\New folder (2)\Nsct test\frontend"

# Try running just vite build (skip tsc -b for now)
result = subprocess.run(
    ["cmd", "/c", "cd", frontend_dir, "&&", "npx", "vite", "build"],
    capture_output=True, text=True, timeout=120
)
print("Return code:", result.returncode)
print("stdout:", result.stdout[:500] if result.stdout else "none")
print("stderr:", result.stderr[:500] if result.stderr else "none")

# Check if dist was created
dist_dir = os.path.join(frontend_dir, "dist")
if os.path.exists(dist_dir):
    print("\nDist contents:", os.listdir(dist_dir)[:10])
else:
    print("\nDist directory not created")