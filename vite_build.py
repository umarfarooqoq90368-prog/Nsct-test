import subprocess, os

frontend_dir = r"D:\New folder (2)\Nsct test\frontend"

print("Running vite build...")
result = subprocess.run(
    ["cmd", "/c", "cd", frontend_dir, "&&", "npx", "vite", "build"],
    capture_output=True, text=True, timeout=180
)
print("Return code:", result.returncode)
print("stdout:", result.stdout[-500:] if len(result.stdout) > 500 else result.stdout)
print("stderr:", result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)

# Check if dist was created
dist_dir = os.path.join(frontend_dir, "dist")
if os.path.exists(dist_dir):
    print("\nDist directory exists!")
    print("Dist contents:", os.listdir(dist_dir)[:15])
    # Check for index.html
    if "index.html" in os.listdir(dist_dir):
        print("✅ index.html found in dist root!")
    else:
        print("❌ index.html NOT found in dist root")
        # List all files
        print("All files:", os.listdir(dist_dir))
else:
    print("\nDist directory NOT created")