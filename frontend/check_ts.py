import subprocess, sys, os

os.chdir(r"D:\New folder (2)\Nsct test\frontend")

# Run tsc -b and capture output
result = subprocess.run(
    ["cmd", "/c", "cd D:\\New folder (2)\\Nsct test\\frontend && npx tsc -b"],
    capture_output=True,
    text=True,
    timeout=120
)

output = result.stdout + result.stderr
if output:
    print("TYPESCRIPT ERRORS:")
    print(output[:3000])
else:
    print("No TypeScript errors! Build successful.")