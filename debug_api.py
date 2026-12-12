import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from django.test import Client
client = Client()

# Try to hit the API users register endpoint
response = client.post(
    '/api/users/register/',
    data={'username': 'newstudent', 'email': 'new@nsct.edu',
          'password': 'testpass123', 'role': 'student',
          'full_name': 'New', 'university': 'NSCT',
          'department': 'CS', 'degree_program': 'BSc'},
    content_type='application/json'
)
print('Status:', response.status_code)
print('Content:', response.content.decode() if isinstance(response.content, bytes) else response.content)