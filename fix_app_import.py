import os

frontend = r'D:\New folder (2)\Nsct test\frontend'

# 1. Fix the import in App.tsx - replace invalid react-bootstrap/css import with proper Bootstrap import
with open(os.path.join(frontend, 'src', 'App.tsx'), 'r') as f:
    content = f.read()

# Replace the invalid import with the correct Bootstrap 5 import
old_import = 'import "react-bootstrap/css/bootstrap.min.css"'
new_import = "import 'bootstrap/dist/css/bootstrap.min.css'"

content = content.replace(old_import, new_import)

with open(os.path.join(frontend, 'src', 'App.tsx'), 'w') as f:
    f.write(content)

print('Fixed: App.tsx import changed from react-bootstrap/css/bootstrap.min.css to bootstrap/dist/css/bootstrap.min.css')