import re, sys

base = r"D:\New folder (2)\Nsct test"

# Read the per-app results
with open("per_app_results.txt", "rb") as f:
    raw = f.read()

text = raw.decode("utf-16")

# Print first 5000 chars to understand the structure
print("=== FIRST 5000 CHARS ===")
print(text[:5000])