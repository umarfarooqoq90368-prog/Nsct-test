import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from users.models import User
print('User._default_manager:', User._default_manager)
print('Type:', type(User._default_manager))
"