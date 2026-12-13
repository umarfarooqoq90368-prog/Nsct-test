import subprocess, os, sys

base = r"D:\New folder (2)\Nsct test"
result = subprocess.run(
    [sys.executable, "manage.py", "test", "--verbosity=2"],
    capture_output=True, text=True, cwd=base, timeout=180
)
with open(os.path.join(base, "test_running_output.txt"), "w") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\nReturn code: {result.returncode}")
print("Done writing test output")