import subprocess, os, json

base = r"D:\New folder (2)\Nsct test"

print("=" * 60)
print("GITHUB PAGES 404 DIAGNOSIS")
print("=" * 60)

# 1. Check .github directory
github_dir = os.path.join(base, ".github")
print("\n1. GITHUB ACTIONS WORKFLOW:")
print(".github exists:", os.path.exists(github_dir))
if os.path.exists(github_dir):
    print("Contents:", os.listdir(github_dir))
    workflows_dir = os.path.join(github_dir, "workflows")
    if os.path.exists(workflows_dir):
        print("Workflows dir exists:", os.path.exists(workflows_dir))
        wfiles = os.listdir(workflows_dir)
        print("Workflow files:", wfiles)
        # Try to read the workflow file
        for wf in wfiles:
            wf_path = os.path.join(workflows_dir, wf)
            print(f"\n  Reading: {wf}")
            try:
                with open(wf_path, 'r') as f:
                    content = f.read()
                # Check for key terms
                print(f"  Contains 'frontend': {'frontend' in content.lower()}")
                print(f"  Contains 'vite': {'vite' in content.lower()}")
                print(f"  Contains 'dist': {'dist' in content.lower()}")
                print(f"  Contains 'npm run build': {'npm run build' in content}")
                print(f"  Contains 'base': {'base' in content.lower()}")
                print(f"  Contains 'basename': {'basename' in content.lower()}")
                print(f"  Contains 'index.html': {'index.html' in content}")
            except Exception as e:
                print(f"  Error reading: {e}")
else:
    print(".github NOT found - no GitHub Actions workflow")

# 2. Check package.json build script
print("\n2. PACKAGE.JSON BUILD SCRIPT:")
with open(os.path.join(base, "frontend", "package.json"), 'r') as f:
    pkg = json.load(f)
    build_script = pkg.get('scripts', {}).get('build', 'N/A')
    print(f"  Build script: {build_script}")
    # Check if there's a dist dir reference
    print(f"  Dist in scripts: {'dist' in str(pkg.get('scripts', {}))}")

# 3. Check vite config
print("\n3. VITE.CONFIG.TS:")
with open(os.path.join(base, "frontend", "vite.config.ts"), 'r') as f:
    content = f.read()
    print(f"  Content: {content.strip()}")
    if "/Nsct-test/" in content:
        print("  ✅ base: '/Nsct-test/' present")
    else:
        print("  ❌ base: '/Nsct-test/' NOT present")

# 4. Check local dist directory
print("\n4. LOCAL DIST DIRECTORY:")
dist_dir = os.path.join(base, "frontend", "dist")
print(f"  exists: {os.path.exists(dist_dir)}")
if os.path.exists(dist_dir):
    files = os.listdir(dist_dir)
    print(f"  files: {files[:10]}")

# 5. Check git log for deployment-related commits
print("\n5. GIT LOG (last 5):")
result = subprocess.run(["git", "log", "--oneline", "-5"], capture_output=True, text=True, cwd=base)
print(result.stdout)

# 6. Check if there's a deployment branch or tag
print("\n6. ALL BRANCHES:")
result2 = subprocess.run(["git", "branch", "-a"], capture_output=True, text=True, cwd=base)
print(result2.stdout)

# 7. Check the latest commit that changed the deployment files
print("\n7. LATEST COMMIT WITH DEPLOYMENT FIXES:")
result3 = subprocess.run(["git", "show", "HEAD --name-only"], capture_output=True, text=True, cwd=base)
print("Files changed in last commit:")
for line in result3.stdout.split('\n'):
    if line.strip():
        print(f"  {line}")

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)