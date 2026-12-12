import os
import re
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

# Check each app's URLs
for app in ['exams', 'analytics', 'chat', 'prompts', 'questions', 'users']:
    path = f"{app}/urls.py"
    if os.path.isfile(path):
        with open(path, "r") as f:
            content = f.read()
        # Extract name= lines
        names = re.findall(r'name="([^"]+)"', content)
        print(f'{app}/urls.py: {names}')
    else:
        print(f'{app}/urls.py: NOT FOUND')