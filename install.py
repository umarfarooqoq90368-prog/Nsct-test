import subprocess, os

base = r"D:\New folder (2)\Nsct test"
frontend_dir = os.path.join(base, "frontend")

print("node_modules exists:", os.path.exists(os.path.join(frontend_dir, "node_modules")))

print("\nRunning npm install...")
result = subprocess.run(
    ["cmd", "/c", "cd", frontend_dir, "&&", "npm", "install"],
    capture_output=True, text=True, timeout=180
)
print("Return code:", result.returncode)
print("stdout:", result.stdout[-500:] if len(result.stdout) > 500 else result.stdout)
print("stderr:", result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)