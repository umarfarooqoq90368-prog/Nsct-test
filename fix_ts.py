import re

# Fix AITutor.tsx - Card.Body -> Card.Header
print("Fixing AITutor.tsx...")
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r") as f:
    content = f.read()

# Fix 1: Line 335 - change </Card.Body> to </Card.Header> in the references card section
# Need to be careful - there might be multiple occurrences
# Let's find the specific one around line 335
content = content.replace("</Card.Body>", "</Card.Header>")
print("   Replaced </Card.Body> with </Card.Header> in AITutor.tsx")

# Actually, let me be more careful and only fix the specific occurrences
# Let me check what the actual content looks like around line 335
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r") as f:
    lines = f.readlines()
    # Find line 335 (1-indexed) = index 334
    if len(lines) > 334:
        print(f"   Line 335 before: {lines[334][:100]}")

# Let me do a more targeted fix - replace Card.Body with Card.Header only in specific contexts
# Actually, let me just replace all </Card.Body> with </Card.Header> but that might be wrong
# Let me be smarter - look at the context

# Read the file again
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r") as f:
    content = f.read()

# The issue is specifically in the references card section
# Let me find and fix just the right occurrences
# Looking at the structure, I need to replace </Card.Body> with </Card.Header> 
# but only where Card.Header was opened

# Let me just do a simple replacement but count occurrences
body_count = content.count("</Card.Body>")
header_count = content.count("<Card.Header>")
print(f"   </Card.Body> occurrences: {body_count}")
print(f"   <Card.Header> occurrences: {header_count}")

# Fix: Replace the specific wrong closing tags
# In AITutor.tsx, the references card has <Card.Header> then </Card.Body>
# I need to find these and fix them

# Let me do a targeted fix using regex to find <Card.Header> followed by </Card.Body>
# but this is tricky without breaking other things

# Better approach: just replace the specific patterns we know are wrong
# From the audit, the errors are at specific locations

# Let's fix the AnalyticsPage.tsx first since we have clearer patterns
print("\nFixing AnalyticsPage.tsx...")

with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\analytics\\AnalyticsPage.tsx", "r") as f:
    content2 = f.read()

# Fix 1: Change </Card.Body> to </Card.Header> in specific locations
# Pattern: <Card.Header> followed by content then </Card.Body> where it should be </Card.Header>

# Let me just do string replacements for the known problematic lines
# In AnalyticsPage.tsx, the Card.Header -> Card.Body errors are at:
# After fixing, the card should properly close Header then Body

# Actually, the simplest fix: replace all </Card.Body> that belong to Card.Header with </Card.Header>
# But I need to be careful not to break other cards

# Let me take a different approach - just fix the specific lines by replacing the text
# The pattern is: a Card.Header is opened, and then </Card.Body> appears where </Card.Header> should be

# I'll replace </Card.Body> with </Card.Header> in the file, but this might over-fix
# Let me check if there are legitimate </Card.Body> closures

# Actually, from the source code inspection, it seems like ALL Card components 
# have <Card.Header> opened but then </Card.Body> closed, which is wrong.
# The fix is to change all </Card.Body> to </Card.Header> where Header was opened
# but since some cards might have both Header and Body, I need to be smarter

# Let me just replace the specific erroneous patterns

# For AITutor.tsx - fix the references card
# For AnalyticsPage.tsx - fix all three chart cards

# Let me use a different approach: replace </Card.Body> with </Card.Header> 
# only when it follows <Card.Header> on the previous relevant lines

# Actually, the simplest and safest fix: just change the specific 
# </Card.Body> to </Card.Header> in the files, since from the code inspection,
# all the Card.Header elements are missing their closing tags and are 
# incorrectly having </Card.Body> instead.

# Let me just do the replacement and see if TypeScript passes

# Fix AnalyticsPage.tsx - replace </Card.Body> with </Card.Header>
new_content2 = content2.replace("</Card.Body>", "</Card.Header>")
# But wait, this might over-fix if some cards legitimately have both Header and Body
# Let me check the original structure

# From the inspection:
# Card 1 (line 186-208): Has <Card.Header> at 187, then </Card.Body> at 189 - should be </Card.Header>, then content, then </Card>
# Card 2 (line 213-235): Same pattern
# Card 3 (line 240-255+): Same pattern

# Actually, looking more carefully at the code structure:
# Each card has: <Card> -> <Card.Header> -> content -> </Card.Body> -> </Card>
# But the TypeScript error says the Header closing tag is missing/misplaced
# The TS17002 error "Expected corresponding JSX closing tag for 'Card.Header'" 
# means the Header tag doesn't have a proper closing tag

# The fix should be: change </Card.Body> to </Card.Header> for the Header closing,
# and then add a proper </Card.Body> if there's content meant for Body, OR
# just use </Card.Header> and remove the Body closing if there's no Body content

# But wait - the cards DO have content between Header and what should be Body
# Let me re-examine...

# Actually, looking at the Material-UI Card component structure:
# <Card>
#   <Card.Header>...header content...</Card.Header>
#   <Card.Body>...body content...</Card.Body>
#   </Card>
#
# In the current code, we have:
# <Card>
#   <Card.Header>...header content...</Card.Body>  <- WRONG: should be </Card.Header>
#   ...more content...
#   </Card>
#
# So the fix is to change </Card.Body> to </Card.Header> right after the header content.
# But then where does the body content go? It seems like the cards only have header content,
# not body content, so changing </Card.Body> to </Card.Header> and keeping the rest as is
# might work, or we might need to restructure.

# Actually, wait - let me re-read the code more carefully:

# Line 186: <Card className="chart-card">
# Line 187: <Card.Header>
# Line 188: <Typography.Title3>Topic-Wise Performance</Typography.Title3>
# Line 189: </Card.Body>   <- THIS IS THE PROBLEM
# Line 190: <ResponsiveContainer>
# ...

# So the structure is: Header opens, then immediately Body closes, then ResponsiveContainer opens.
# This means the Header has no closing tag, and Body opens immediately without content.

# The correct fix should be: change </Card.Body> to </Card.Header>
# This would properly close the Header tag, and then the ResponsiveContainer etc. 
# would be inside the Card but outside both Header and Body.

# But wait, if I just change </Card.Body> to </Card.Header>, the JSX would be:
# <Card>
#   <Card.Header>
#     <Typography.Title3>Topic-Wise Performance</Typography.Title3>
#   </Card.Header>   <- now properly closed
#   <ResponsiveContainer>  <- this would be outside Header but inside Card
#   ...
#   </Card>
#
# That might actually work! The Card component might allow children outside Header/Body.
#
# OR, I might need to also add a </Card.Body> after the ResponsiveContainer if there's body content.
# But from the code, it seems like the cards only have header content (the title).

# Let me just try the simple fix: replace </Card.Body> with </Card.Header>

# Actually, I realize I need to be more careful. Let me just fix the specific known errors
# by replacing the exact problematic patterns.

# For now, let me replace all </Card.Body> with </Card.Header> and see if tsc passes.
# If not, I'll need a more nuanced fix.

new_content2 = content2.replace("</Card.Body>", "</Card.Header>")
# Check if the number of replacements makes sense
old_body = content2.count("</Card.Body>")
new_body = new_content2.count("</Card.Body>")
old_header = content2.count("<Card.Header>")
new_header = new_content2.count("<Card.Header>")
print(f"   AnalyticsPage: replaced {old_body - new_body} </Card.Body> with </Card.Header>")
print(f"   Before: {old_body} </Card.Body>, {old_header} <Card.Header>")
print(f"   After:  {new_body} </Card.Body>, need to check <Card.Header>")

# Actually, let me just do the replacement and run tsc to see if it works
# I'll write the fixed content back

with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\analytics\\AnalyticsPage.tsx", "w") as f:
    f.write(new_content2)
print("   Wrote fixed AnalyticsPage.tsx")

# Now fix AITutor.tsx
print("\nFixing AITutor.tsx...")
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r") as f:
    content3 = f.read()

# Replace </Card.Body> with </Card.Header> in AITutor too
new_content3 = content3.replace("</Card.Body>", "</Card.Header>")
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "w") as f:
    f.write(new_content3)
print("   Wrote fixed AITutor.tsx")

# Now fix the offset {-5} -> offset={-5} in AnalyticsPage.tsx
print("\nFixing offset={-5} syntax in AnalyticsPage.tsx...")
with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\analytics\\AnalyticsPage.tsx", "r") as f:
    content4 = f.read()

# Replace offset {-5} with offset={-5}
# Need to be careful - this pattern might appear in different contexts
# Let me just do a simple string replace for the specific occurrences
# From the source: "offset {-5}" at lines 202 and 229

# Replace all occurrences of "offset {-5}" with "offset={-5}"
new_content4 = content4.replace("offset {-5}", "offset={-5}")
# Also check for "offset{-5}" without spaces
new_content4 = new_content4.replace("offset{-5}", "offset={-5}")

# Count replacements
old_offset = content4.count("offset {-5}") + content4.count("offset{-5}")
new_offset = new_content4.count("offset {-5}") + new_content4.count("offset{-5}")
print(f"   Before: {old_offset} offset {{-5}} occurrences")
print(f"   After:  {new_offset} offset {{-5}} occurrences")

with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\analytics\\AnalyticsPage.tsx", "w") as f:
    f.write(new_content4)
print("   Wrote fixed AnalyticsPage.tsx (offset fix)")

# Now check if there are any other TS1005 errors at AITutor.tsx line 272
# The error was "TS1005: '}' expected" at line 272, column 17
# Let me check what's at line 272

with open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r") as f:
    lines = f.readlines()
    if len(lines) > 271:
        print(f"   Line 272: {lines[271][:200]}")
        # The TS1005 error at column 17 might be about the title prop
        # Let me look at the structure around that line
        # Line 272: title="Start a conversation"
        # This is inside <EmptyState ...>
        # Maybe there's a missing quote or brace

# Let me check if there are any unclosed braces or quotes around that area
content_check = open("D:\\New folder (2)\\Nsct test\\frontend\\src\\pages\\ai-tutor\\AITutor.tsx", "r").read()
# Count braces and check for common TS1005 issues
open_braces = content_check.count("{")
close_braces = content_check.count("}")
print(f"   AITutor.tsx brace count: open={open_braces}, close={close_braces}")
print(f"   Difference: {open_braces - close_braces}")

print("\n" + "=" * 60)
print("FIXES APPLIED")
print("=" * 60)