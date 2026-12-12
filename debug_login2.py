import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from users.models import User
from django.contrib.auth import authenticate, login

# Create a user
user = User.objects.create(
    username='testadmin',
    email='admin@nsct.edu',
    password='testpass123',
    role='super_admin',
)
print('User created:', user.username)
print('User role:', user.role)
print('User password set:', user.check_password('testpass123'))

# Authenticate
user_auth = authenticate(username='testadmin', password='testpass123')
print('Authentication result:', user_auth)
if user_auth:
    print('User authenticated successfully')
    # Try login
    from django.test import Client
    client = Client()
    login_result = client.login(username='testadmin', password='testpass123')
    print('Client login result:', login_result)
else:
    print('Authentication failed')

# Check all users
print()
print('All users:')
for u in User.objects.all():
    print('  ', u.username, 'role=', u.role, ', pwcheck=', u.check_password('testpass123'))