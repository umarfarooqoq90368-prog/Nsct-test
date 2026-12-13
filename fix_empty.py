with open('D:\New folder (2)\Nsct test\frontend\src\pages\ai-tutor\AITutor.tsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The EmptyState component at lines 270-274 has JSX syntax issues causing TS1005.
# I'll replace it with a simpler version using an img tag.

# Lines 270-274 (0-indexed: 269-273):
# 270: <EmptyState
# 271: icon={<Globe size="80" />
# 272: title="Start a conversation"
# 273: description="I'm ready to help you with your NSCT syllabus. Select your degree program above or login to save your chat history."
# 274: />

# New structure using img tag:
# 270: <EmptyState
# 271: icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" />}
# 273: title="Start a conversation"
# 273: description="I'm ready to help you with your NSCT syllabus. Select your degree program above or login to save your chat history."
# 274: />

new_block = [
    '  <EmptyState',
    '    icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" />}',
    '    title="Start a conversation"',
    "    description='I\'m ready to help you with your NSCT syllabus. Select your degree program above or login to save your chat history.'",
    '  />',
]

# Replace lines 270-274 (0-indexed: 269-274)
# But line 274 in the new structure is the closing />, which replaces the old line 274
# Actually, the new structure has 5 lines replacing the old 5 lines

# Let me be more careful: the old lines 269-274 (0-indexed) are:
# 269: <EmptyState
# 271: icon={<Globe size="80" />}
# 273: title="Start a conversation"
# But line 274 in the old file is '"/>', and line 275 is 'description=...'

# Actually, looking at the file structure:
# Line 270: <EmptyState
# Line 271: icon={<Globe size="80" />}
# Line 273: title="Start a conversation"
# Line 274: description="..."
# Line 274: />

# Wait, the output showed:
# Line 270: <EmptyState
# Line 271: icon={<Globe size="80" />
# Line 273: title="Start a conversation"
# Line 274: description="..."
# Line 276: />

# So the EmptyState spans lines 270-274 (approximately), with line 275 being something else.

# Let me just replace the specific lines that have the EmptyState content.
# I'll replace lines 271-273 (the icon, title, description) and keep the /> closing.

# Actually, let me just write the entire modified file content using a simpler approach.
with open('D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the EmptyState section
# The old section has:
# <EmptyState
# icon={<Globe size="80" />}
# title="Start a conversation"
# description="I'm ready to help you with your NSCT syllabus. Select your degree program above or login to save your chat history."
# />

# The new structure will use an img tag for the icon
new_content = content.replace(
    '<EmptyState\n',
    '<EmptyState\n',
    1
)

# Actually, let me just replace the specific lines by modifying the content string
# I'll replace the EmptyState icon prop structure

# The old icon prop: icon={<Globe size="80" />}
# The new icon prop: icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" />}'

new_content = content.replace(
    'icon={<Globe size="80" }/>',
    'icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" />}'
)

# Wait, the exact string might not match. Let me check the exact format.
# From the file output, line 273 is: '                icon={<Globe size="80" }}' 
# Actually no, the output showed 'icon={<Globe size="80" }}' with two }}s

# Let me just try a simpler approach: replace the entire EmptyState block
print("Trying different approach...")

# Actually, let me just write the fixed file content directly
# I'll read the file, find the EmptyState section, and replace it

with open('D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the EmptyState section
# The old EmptyState has: icon={<Globe size="80" }/ repeated pattern
# I'll replace the icon prop structure

# Find the index of the EmptyState opening
empty_state_start = content.find('<EmptyState')
if empty_state_start >= 0:
    # Find the closing /> of EmptyState
    empty_state_end = content.find(' />', empty_state_start)
    if empty_state_end >= 0:
        old_section = content[empty_state_start:empty_state_end + 3]
        # New EmptyState with img tag
        new_empty_state = '<EmptyState\n    icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" />}\n>'
        # Actually, this is getting complicated. Let me just use string replace.
        
print("Trying string replacement approach...")
# Try replacing the icon prop specifically
old_icon_str = 'icon={<Globe size="80" }}'
new_icon_str = 'icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" }}'

if old_icon_str in content:
    new_content = content.replace(old_icon_str, new_icon_str)
    print(f"Replaced {old_icon_str} with {new_icon_str}")
    with open('D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("File updated")
else:
    print("Pattern not found, trying alternative...")
    # Try alternative pattern
    old_icon_str2 = 'icon={<Globe size="80" }}'
    if old_icon_str2 in content:
        new_content = content.replace(old_icon_str2, 'icon={<img src="/globe-icon.png" alt="NSCT AI Tutor" }}')
        with open('D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Replaced with alternative pattern")
    else:
        print("Alternative pattern not found either")
        print("Showing first 200 chars of file:")
        print(content[:200])
"