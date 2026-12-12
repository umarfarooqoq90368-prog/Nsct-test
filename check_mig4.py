import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from users.models import User, UserManager
from django.contrib.auth import get_user_model

User = get_user_model()
print('User._default_manager:', User._default_manager)
print('Type:', type(User._default_manager))
print('Manager class __name__:', type(User._default_manager).__name__)
print()
print('UserManager class:', UserManager)
print('UserManager Bases:', UserManager.__bases__)
print()
print('User._meta.managers:', User._meta.managers)
print()
# Check the manager methods
print('Has _create_user:', hasattr(User._default_manager, '_create_user'))
print('Has create_superuser:', hasattr(User._default_manager, 'create_superuser'))