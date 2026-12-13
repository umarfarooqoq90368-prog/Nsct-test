import subprocess, os

base = r'D:\New folder (2)\Nsct test'
frontend = os.path.join(base, 'frontend')
aitutor = os.path.join(frontend, 'src', 'pages', 'ai-tutor', 'AITutor.tsx')

print('=' * 60)
print('PHASE 2: Fixing TypeScript errors in AITutor.tsx')
print('=' * 60)

# Read the file
with open(aitutor, 'r') as f:
    content = f.read()

lines = content.split('\n')

# Fix 1: TS1005 at line 272 - change Globe size="80" to include title prop
# Original line 271 (0-indexed: 270): icon={<Globe size="80" />
# Original line 272 (0-indexed: 271): title="Start a conversation"
# Fix: make title a prop of Globe

# Let me find the exact lines
for i in range(265, 280):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i]}')

print()

# Fix 1: Change the Globe component to include title as a prop
# The issue: <Globe size="80" /> followed by title="Start a conversation" as trailing text
# Fix: <Globe size="80" title="Start a conversation" />

# Let's replace the relevant section
# Find the line with "<Globe size="80" />" and the line with "title="Start a conversation""

new_content = content

# Fix 1: Replace the Globe line and remove the trailing title line
# We need to change "<Globe size=\"80\" />" to "<Globe size=\"80\" title=\"Start a conversation\" />"
# and remove the standalone "title=\"Start a conversation\"\" line

# First, let's find and replace
old_globe = '                icon={<Globe size="80" />'
new_globe = '                icon={<Globe size="80" title="Start a conversation" />}'

print(f'Looking for: {repr(old_globe)}')
print(f'Will replace with: {repr(new_globe)}')

if old_globe in new_content:
    new_content = new_content.replace(old_globe, new_globe)
    print('Fix 1: Replaced Globe component with title prop')
else:
    print('Fix 1: Could not find exact Globe pattern, trying alternative...')
    # Try alternative
    for i, line in enumerate(lines):
        if 'Globe size="80"' in line:
            print(f'Found Globe on line {i+1}: {repr(line)}')
            # Check if title line follows
            if i+1 < len(lines):
                print(f'Next line {i+2}: {repr(lines[i+1])}')
            break

# Now remove the standalone title line (line 272 in 1-indexed = line 271 in 0-indexed)
# We need to find and remove the "title=\"Start a conversation\"" line
# But we need to be careful - after fix 1, the title is now inside Globe

# Let me look at the structure around lines 270-273
print()
print('Lines 270-274 (0-indexed):')
for i in range(270, min(275, len(lines))):
    print(f'  {i+1}: {repr(lines[i])}')

# Fix 2: Change </Card.Header> to </Card.Body> on line 295 (1-indexed) = line 294 (0-indexed)
print()
print('Fix 2: Changing </Card.Header> to </Card.Body> on line 295')

# For fix 2, line 295 (1-indexed) = line 294 (0-indexed)
# But let me verify what's on line 294
if 294 < len(lines):
    print(f'Line 295 (0-indexed 294): {repr(lines[294])}')
if 295 < len(lines):
    print(f'Line 296 (0-indexed 295): {repr(lines[295])}')

# The fix: change </Card.Header> to </Card.Body> on the line that currently has </Card.Header>
# Looking at the output, line 295 (1-indexed) is: `>>> Line 295:           </Card.Header>`
# But wait, from the earlier output it was: `Line 295:           </Card.Header>`

# Actually, from the run_check.py output:
# >>> Line 295:           </Card.Header>
# This is the line that needs to change

# Let me search for </Card.Header> in the content and replace with </Card.Body>
card_header_pattern = '          </Card.Header>'
card_body_pattern = '          </Card.Body>'

# Count how many times </Card.Header> appears
header_count = new_content.count('          </Card.Header>')
body_count = new_content.count('          </Card.Body>')
print(f'Current </Card.Header> count: {header_count}')
print(f'Current </Card.Body> count: {body_count}')

# We need to replace the specific </Card.Header> at the position of the TS error
# Let me find the exact context

# From the code inspection, the first Card has:
# <Card className="chat-card"> (line 267)
# <Card.Body> (line 268) - opened
# ...content...
# </Card.Header> (line 295) - WRONG, should be </Card.Body>
# </Card> (line 296)

# The second Card has:
# <Card className="send-card"> (line 299)
# <Card.Header> (line 300) - opened
# <Typography.Title4>Ask Your AI Tutor</Typography.Title4> (line 301)
# </Card.Header> (line 302) - this one correctly closes the Header
# <Card.Body> (line 303) - opened
# ...form content...
# </Card.Header> (line 326) - WRONG, should be </Card.Body>
# </Card> (line 327)

# So there are two incorrect </Card.Header> that need to become </Card.Body>
# But wait, line 302's </Card.Header> is correct (it closes the Header opened on line 300)
# Only lines 295 and 326 need to change

# Let me be more precise. Let me find all </Card.Header> and identify which ones to change.
print()
print('Searching for </Card.Header> patterns...')

# Split into lines and analyze
for i, line in enumerate(lines):
    if '</Card.Header>' in line:
        # Check context - is there a <Card.Body> before it without a matching </Card.Body>?
        header_open_count = sum(1 for j in range(i) if '<Card.Header>' in lines[j])
        body_open_count = sum(1 for j in range(i) if '<Card.Body>' in lines[j] and j < i)
        body_close_count = sum(1 for j in range(i) if '</Card.Body>' in lines[j] and j < i)
        print(f'Line {i+1}: {line.strip()} | Header opens before: {header_open_count} | Body opens before: {body_open_count} | Body closes before: {body_close_count}')

# Fix 2 and 3: Replace the two erroneous </Card.Header> with </Card.Body>
# The first one is around line 295, the second around line 326

# Let me use a more targeted approach - replace only the specific occurrences
# that are problematic

# From the analysis:
# - First Card: </Card.Header> on line 295 should be </Card.Body> (Card.Body opened on line 268, never closed)
# - Second Card: </Card.Header> on line 326 should be </Card.Body> (Card.Body opened on line 303, never closed)

# The </Card.Header> on line 302 is correct (closes <Card.Header> on line 300)

# Let me just do the replacements carefully

# For Fix 1: Replace the Globe line
if old_globe in new_content:
    new_content = new_content.replace(old_globe, new_globe)
    print('Fix 1 applied: Globe now has title prop')
else:
    print('Fix 1: Failed to apply')

# For Fix 2: Change the </Card.Header> that should be </Card.Body>
# We need to change line 295 (1-indexed) from </Card.Header> to </Card.Body>
# But we need to be careful not to change line 302 which is correct

# Let me find the exact line 295 content
target_line_295 = lines[294] if 294 < len(lines) else ''
target_line_326 = lines[325] if 325 < len(lines) else ''

print(f'Line 295 (0-indexed 294): {repr(target_line_295)}')
print(f'Line 326 (0-indexed 325): {repr(target_line_326)}')

# Check if line 302 also has </Card.Header>
if 301 < len(lines):
    print(f'Line 302 (0-indexed 301): {repr(lines[301])}')

# The approach: replace the specific </Card.Header> occurrences
# Strategy: replace only the ones at lines 295 and 326, not line 302

# Let me try a different approach - replace based on surrounding context
# First </Card.Header> (line 295): this is in the first Card (chat-card)
# Second </Card.Header> (line 326): this is in the second Card (send-card)
# The correct </Card.Header> (line 302): this is in the second Card's Header

# Since the lines might have slight variations, let me just do string replacement
# with the exact content we found

# Replace </Card.Header> at the position near line 295
# We'll replace '          </Card.Header>' but only the specific ones

# Actually, let me just replace all </Card.Header> with </Card.Body> and then fix the one that should remain as Header
# No, that's too blunt. Let me be precise.

# From the inspection output, the structure is:
# First Card (chat-card):
#   Line 267: <Card className="chat-card">
#   Line 268: <Card.Body>
#   Lines 269-293: content
#   Line 295: </Card.Header>  <- WRONG, should be </Card.Body>
#   Line 296: </Card>
#
# Second Card (send-card):
#   Line 299: <Card className="send-card">
#   Line 300: <Card.Header>
#   Line 301: <Typography.Title4>Ask Your AI Tutor</Typography.Title4>
#   Line 302: </Card.Header>  <- CORRECT, closes the Header
#   Line 303: <Card.Body>
#   Lines 304-325: form content
#   Line 326: </Card.Header>  <- WRONG, should be </Card.Body>
#   Line 327: </Card>

# So I need to change:
# 1. Line 295: </Card.Header> -> </Card.Body> (first card, no Header was opened)
# 2. Line 326: </Card.Header> -> </Card.Body> (second card, Body was opened but never closed)

# The line 302 </Card.Header> is correct and should stay.

# Let me do the replacements by line number
print()
print('Applying fixes...')

# Fix 2: Change line 295 (0-indexed 294) from </Card.Header> to </Card.Body>
if '</Card.Header>' in target_line_295 and 'chat-card' in lines[266]:  # check it's the first card
    # Replace the specific line
    lines[294] = target_line_295.replace('</Card.Header>', '</Card.Body>')
    print('Fix 2 applied: Line 295 changed from </Card.Header> to </Card.Body>')
else:
    print('Fix 2: Could not identify line 295 as first card target, trying alternative...')
    # Try generic replacement
    for i, line in enumerate(lines):
        if '</Card.Header>' in line and i > 280 and i < 310:
            lines[i] = line.replace('</Card.Header>', '</Card.Body>')
            print(f'  Replaced line {i+1}')
            break

# Fix 3: Change line 326 (0-indexed 325) from </Card.Header> to </Card.Body>
if '</Card.Header>' in target_line_326:
    # Check if this is the second card's incorrect </Card.Header>
    # Line 326 should be in the send-card section
    lines[325] = target_line_326.replace('</Card.Header>', '</Card.Body>')
    print('Fix 3 applied: Line 326 changed from </Card.Header> to </Card.Body>')
else:
    print('Fix 3: Could not identify line 326 target')
    # Try generic replacement
    for i, line in enumerate(lines):
        if '</Card.Header>' in line and i > 310 and i < 330:
            lines[i] = line.replace('</Card.Header>', '</Card.Body>')
            print(f'  Replaced line {i+1}')
            break

# Fix 1: Also need to remove the duplicate title line or adjust
# After making Globe have title prop, the standalone "title="Start a conversation"" 
# line should be removed since title is now a prop of Globe

# Let me check what the content looks like now
print()
print('Checking content after fixes...')
for i in range(268, 278):
    if i < len(lines):
        print(f'Line {i+1}: {lines[i]}')

# Write the fixed content back
fixed_content = '\n'.join(lines)

# Write back to file
with open(aitutor, 'w') as f:
    f.write(fixed_content)

print('\nFixed file written. Verifying...')

# Now run tsc -b to verify
result = subprocess.run(
    ['cmd', '/c', 'cd', frontend + ' && npx tsc -b 2>&1'],
    capture_output=True, text=True, timeout=120
)

print('STDOUT:')
print(result.stdout)
print('STDERR (last 500 chars):')
print(result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)
print('EXIT CODE:', result.returncode)
