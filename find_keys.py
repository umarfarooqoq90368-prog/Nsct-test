#!/usr/bin/env python
import os, re, sys

base = r"D:\New folder (2)\Nsct test"
patterns = [r'sk-[a-zA-Z0-9]+', r'DEEPSEEK_API_KEY\s*=', r'OPENAI_API_KEY\s*=', r'GEMINI_API_KEY\s*=']

found = []
for root, dirs, files in os.walk(base):
    skip = any(x in root for x in ['\.git', 'venv', 'env', 'node_modules', '__pycache__'])
    if skip:
        continue
    for f in files:
        fp = os.path.join(root, f)
        try:
            with open(fp, 'rb') as fh:
                raw = fh.read(5000)
            text = raw.decode('utf-8', errors='replace')
            for pat in patterns:
                matches = re.findall(pat, text)
                if matches:
                    found.append((fp, pat, matches))
        except:
            pass

for fp, pat, matches in found:
    print(f'FILE: {fp}')
    print(f'PATTERN: {pat}')
    print(f'MATCHES: {matches}')
    print()