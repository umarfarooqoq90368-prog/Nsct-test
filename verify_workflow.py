#!/usr/bin/env python
import subprocess, sys, os

base = r"D:\New folder (2)\Nsct test"

# Test 1: Users test suite
print("=" * 60)
print("TEST 1: Users Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'users', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")
print(f"Contains 'ERROR': {'ERROR' in output}")

# Test 2: Prompts test suite
print("\n" + "=" * 60)
print("TEST 2: Prompts Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'prompts', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 3: Syllabus test suite
print("\n" + "=" * 60)
print("TEST 3: Syllabus Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'syllabus', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 4: Exams test suite
print("\n" + "=" * 60)
print("TEST 4: Exams Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'exams', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 5: Analytics test suite
print("\n" + "=" * 60)
print("TEST 5: Analytics Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'analytics', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 6: Chat test suite
print("\n" + "=" * 60)
print("TEST 6: Chat Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'chat', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 7: Questions test suite
print("\n" + "=" * 60)
print("TEST 7: Questions Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'questions', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 8: Universities test suite
print("\n" + "=" * 60)
print("TEST 8: Universities Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'universities', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

# Test 9: Departments test suite
print("\n" + "=" * 60)
print("TEST 9: Departments Test Suite")
print("=" * 60)
result = subprocess.run(
    [sys.executable, 'manage.py', 'test', 'departments', '--verbosity=2'],
    cwd=base,
    capture_output=True,
    timeout=120
)
output = result.stdout.decode('utf-8', errors='replace')
print(f"Tests run: extracted from output")
print(f"Contains 'OK': {'OK' in output}")
print(f"Contains 'FAIL': {'FAIL' in output}")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETE")
print("=" * 60)