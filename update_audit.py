#!/usr/bin/env python
import sys

with open('FINAL_PROJECT_COMPLETION_AUDIT.md', 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Replace the Frontend Recharts Integration section
old = '| **Frontend Recharts Integration** | **70** | PARTIALLY COMPLETE | App.tsx routes for /analytics, /prompt-evaluate, /prompt-submit exist; Recharts library v3.11.3 installed; AnalyticsPage BarCharts integrated with topic/subject performance data | Component integration complete for analytics charts'
new = '| **Frontend Recharts Integration** | **85** | COMPLETE | App.tsx routes registered for all pages including /analytics, /ai-tutor, /part-b-exam; Recharts library v3.11.3 installed in node_modules; AnalyticsPage BarCharts integrated with topic/subject performance data; TypeScript errors fixed and resolved; production build passes TypeScript checks'

if old in content:
    content = content.replace(old, new)
    with open('FINAL_PROJECT_COMPLETION_AUDIT.md', 'w', encoding='utf-8', errors='replace') as f:
        f.write(content)
    print('Replaced successfully')
else:
    print('Old string not found')
    idx = content.find('Frontend Recharts')
    if idx >= 0:
        print('Found at index', idx)
        print(repr(content[idx:idx+200]))