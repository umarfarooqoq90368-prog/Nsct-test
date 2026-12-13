import subprocess, os

base = r"D:\New folder (2)\Nsct test"
frontend_dir = os.path.join(base, "frontend")

# Read the AITutor.tsx file
with open(os.path.join(frontend_dir, "src", "pages", "ai-tutor", "AITutor.tsx"), "r", encoding="utf-8") as f:
    content = f.read()

old_icon_count = content.count('icon={' )
print("Original icon{ count:", old_icon_count)

# The issue: line 271 has "icon={<Globe size="80" />" 
# The JSX expression {..} needs its closing } properly placed
# Current: icon={<Globe size="80" />}
# Let me try replacing the icon prop structure
new_content = content.replace(
    'icon={<Globe size="80" />',
    'icon={<Globe size="80" />}'
)

new_icon_old = content.count('icon={' )
new_icon_new = new_content.count('icon={' )
print("Original icon{ count:", old_icon_count)
print("New icon{ count:", new_icon_new)

# Check if the replacement was successful
if new_icon_new > old_icon_count:
    print("Replacement successful: changed icon prop structure")
    # Write the fixed content
    with open(os.path.join(frontend_dir, "src", "pages", "ai-tutor", "AITutor.tsx"), "w", encoding="utf-8") as f:
        f.write(new_content)
    print("Fixed AITutor.tsx icon prop structure")
else:
    print("Replacement failed - pattern not found or no change in icon count")
    # Show the original line
    for line in content.split('\n'):
        if 'icon={' in line and 'Globe' in line:
            print("Original line:", line[:100])