import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from programs.models import Program
from subjects.models import Subject

# Get the program we just created
program = Program.objects.get(id=1)

# Create a subject associated with the program
subject = Subject.objects.create(
    name='Computer Science',
    code='CS101',
    program=program,
    description='Introduction to Computer Science',
    credit_hours=3,
    is_core=True,
    semester_offered=1,
)
print(f'Created subject: {subject.name} (id={subject.id}, program={program.name})')