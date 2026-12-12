import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from users.models import User, UserManager

# Check the manager
print('User._default_manager:', User._default_manager)
print('Type:', type(User._default_manager))
print()

# Check the model's meta managers
print('User._meta.managers:', User._meta.managers)
for m in User._meta.managers:
    print(f'  Manager: {m}')
    print(f'  Manager type: {type(m)}')
    print(f'  Manager class: {type(m).__name__}')
print()

# Try creating a user with the custom manager
print('Trying custom manager._create_user...')
try:
    u = UserManager._create_user(
        email='test@nsct.edu',
        password='testpass123',
        role='super_admin',
    )
    print(f'Success: {u.username}, role={u.role}, student_id={u.student_id}')
except Exception as e:
    print(f'Error: {e}')

# Try create_superuser with custom manager
print()
print('Trying custom manager.create_superuser...')
try:
    u = UserManager.create_superuser(
        email='test@nsct.edu',
        password='testpass123',
    )
    u.role = 'super_admin'
    u.save(update_fields=['role'])
    print(f'Success: {u.username}, role={u.role}, student_id={u.student_id}')
except Exception as e:
    print(f'Error: {e}')

# Try the default manager
print()
print('Trying default manager.create_superuser...')
try:
    u = User._default_manager.create_superuser(
        username='test2',
        email='test2@nsct.edu',
        password='testpass123',
    )
    print(f'Success: {u.username}, role={u.role}, student_id={u.student_id}')
except Exception as e:
    print(f'Error: {e}')