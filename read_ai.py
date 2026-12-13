with open(r'D:\New folder (2)\Nsct test\frontend\src\pages\ai-tutor\AITutor.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()
print(f'Total lines: {len(lines)}')
for i in range(239, min(350, len(lines))):
    print(f'{i+1:3d}: {lines[i][:150]}')