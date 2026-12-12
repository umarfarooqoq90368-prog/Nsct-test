import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from programs.models import Program

# Create a BS Computer Science program
program = Program.objects.create(
    major='cs',
    degree_type='bscs',
    degree_level='undergrad',
    name='Bachelor of Science in Computer Science',
    short_name='BSCS',
    description='BS Computer Science program'
)
print(f'Created program: {program.name} (id={program.id})')