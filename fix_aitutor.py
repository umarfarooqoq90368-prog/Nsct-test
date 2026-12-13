import os

base = r'D:\New folder (2)\Nsct test'
aitutor = os.path.join(base, 'frontend', 'src', 'pages', 'ai-tutor', 'AITutor.tsx')

with open(aitutor, 'r') as f:
    lines = f.readlines()

print('=== Current lines 269-275 (0-indexed) ===')
for i in range(269, 275):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i].rstrip()}')

# The structure is:
# Line 270 (1-indexed): <EmptyState
# Line 271 (1-indexed): icon={<Globe size="80" />}
# Line 272 (1-indexed): title="Start a conversation"
# Line 273 (1-indexed): description="I'm ready..."
# Line 274 (1-indexed): />

# Fix: Make title a prop of Globe, remove separate title prop
# New structure:
# Line 270: <EmptyState
# Line 271: icon={<Globe size="80" title="Start a conversation" />}
# Line 272: description="I'm ready..."
# Line 273: />

# Step 1: Modify line 271 (0-indexed 270) to include title in Globe
old_icon = lines[270]
print(f'\nOld icon line: {repr(old_icon)}')
lines[270] = '                icon={<Globe size="80" title="Start a conversation" />}'
print(f'New icon line: {repr(lines[270])}')

# Step 2: Remove line 272 (0-indexed 271) which is the standalone title prop
# This is the line: '                title="Start a conversation"'
removed = lines.pop(271)
print(f'Removed line 272 (title prop): {repr(removed)}')

print('\n=== Lines after fixes ===')
for i in range(269, 275):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i].rstrip()}')

# Write the fixed content
with open(aitutor, 'w') as f:
    f.write(''.join(lines))

print('\nFile written successfully')