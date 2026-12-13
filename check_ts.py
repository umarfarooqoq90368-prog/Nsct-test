#!/usr/bin/env python
import subprocess, sys, os

os.chdir(r"D:\New folder (2)\Nsct test\frontend")

# Run tsc -b 
result = subprocess.run(
    ["cmd", "/c", "cd D:\\New folder (2)\\Nsct test\\frontend && npx tsc -b"],
    capture_output=True,
    text=True,
    timeout=120
)

print("=== TypeScript Compiler Results ===")
print("stdout:", result.stdout[:3000] if result.stdout else "no stdout")
print("stderr:", result.stderr[:1000] if result.stderr else "no stderr")

if result.returncode == 0:
    print("\n✅ TypeScript compilation SUCCESSFUL - no errors")
else:
    print(f"\n❌ TypeScript compilation FAILED - exit code {result.returncode}")