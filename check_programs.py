import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from programs.models import Program

programs = Program.objects.all()
print(f'Programs: {programs.count()}')
for p in programs:
    print(f'  {p.id}: {p.name} - {p.major}')