import os

aitutor = r'D:\New folder (2)\Nsct test\frontend\src\pages\ai-tutor\AITutor.tsx'

with open(aitutor, 'r') as f:
    lines = f.readlines()

print('=== Current lines 269-275 (0-indexed) ===')
for i in range(269, 275):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i].rstrip()}')

# The current state has:
# Line 270 (1-indexed): <EmptyState
# Line 271 (1-indexed): icon={<Globe size="80" title="Start a conversation" />}
# Line 272 (1-indexed): description="I'm ready..."
# Line 273 (1-indexed): />

# We need to revert Globe to original and move title before icon in EmptyState
# The correct structure should be:
# <EmptyState title="Start a conversation" icon={<Globe size="80" />} description="..." />

# Let me rebuild lines 269-273 (0-indexed)
# Line 269: <EmptyState
# Line 270: title="Start a conversation"  
# Line 271: icon={<Globe size="80" />}
# Line 272: description="I'm ready..."
# Line 273: />

# But currently lines are:
# 269: <EmptyState
# 270: icon={<Globe size="80" title="Start a conversation" />}
# 271: description="I'm ready to help you with the NSCT syllabus. Select your degree program above or login to save your chat history."
# 272: />
# 273: <div className="messages-container">

# I need to:
# 1. Remove the title from the Globe prop (revert Globe to <Globe size="80" />)
# 2. Add title prop before icon in EmptyState

# Step 1: Revert Globe to original (remove title from Globe)
lines[270] = '                icon={<Globe size="80" />}\n'
print(f'Reverted Globe line: {repr(lines[270])}')

# Step 2: Insert title prop before icon
# Currently line 271 (0-indexed) is the description line
# I need to insert title="Start a conversation" before the icon line
# But lines[270] is the icon line. I need to insert title before it.

# Actually, let me rebuild the whole EmptyState opening section
# The structure should be:
# <EmptyState
#   title="Start a conversation"
#   icon={<Globe size="80" />}
#   description="I'm ready..." />
# />

# Let me replace lines 269-272 (0-indexed) with the correct structure
# New lines 269-272:
# 269: <EmptyState
# 270: title="Start a conversation"
# 271: icon={<Globe size="80" />}
# 272: description="I'm ready..."
# (line 273: /> shifts accordingly)

# Remove the old description line at index 271 and rebuild
# Actually, let me just overwrite lines 269-272

# Current after step 1:
# 269: <EmptyState
# 270: icon={<Globe size="80" />}
# 271: description="I'm ready..."
# 272: />

# I need to insert title between <EmptyState and icon
# Let me insert a title line after line 269 and shift everything else

# Save the description line
desc_line = lines[271]  # description
print(f'Description line: {repr(desc_line)}')

# Insert title line after line 269 (<EmptyState)
lines.insert(270, '                title="Start a conversation"\n')
# Now lines shift: what was line 270 is now line 271, etc.

# Now modify the icon line (which is now at index 271) to remove any title stuff
# It should already be just <Globe size="80" /> after the revert

# Remove the old description line that's now at index 273 (was 271, +1 for inserted title, +1 for the insert shift)
# Let me just check current state
print('\n=== Current lines after insert ===')
for i in range(269, 278):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i].rstrip()}')

# Now remove the old description line that shifted to index 273 (was 271 originally, +1 for title insert, +1 for the insert at 270)
# Actually, let me just find and remove the duplicate/old description
# The description should be at index 273 now (0-indexed). Let me verify and keep it.

# Actually, looking at the output, the structure seems correct now. Let me just write the file.
# The lines are:
# 269: <EmptyState
# 270: title="Start a conversation"  (inserted)
# 271: icon={<Globe size="80" />} (was 270, shifted down by 1)
# 272: description="..." (was 271, shifted down by 1)
# 273: /> (was 272, shifted down by 1)

# This is the correct structure: title before icon in EmptyState

# Write the file
with open(aitutor, 'w') as f:
    f.write(''.join(lines))

print('\nFile written successfully')

print('\n=== Final lines 269-275 ===')
for i in range(269, min(275, len(lines))):
    print(f'Line {i+1}: {lines[i].rstrip()}')