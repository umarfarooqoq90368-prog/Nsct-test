import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from django.test import Client
client = Client()

# Try to hit the API users endpoint
response = client.get('/api/users/')
print('GET /api/users/ status:', response.status_code)

response = client.post('/api/users/',
    data={'username': 'newstudent', 'email': 'new@nsct.edu',
          'password': 'testpass123', 'role': 'student'},
    content_type='application/json')
print('POST /api/users/ status:', response.status_code)
if hasattr(response, 'data'):
    print('Response data:', response.data)
else:
    print('Response content:', response.content[:200] if len(response.content) < 200 else response.content[:200] + '...')