import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from users.models import User
from exams.models import Examination
import django.utils.timezone as tz

# Get the test student
user = User.objects.get(username='teststudent')
print(f'User: {user.username}, student_id: {user.student_id}, role: {user.role}')

# Start a Part A examination
start_time = tz.now()
end_time = start_time + tz.timedelta(minutes=120)

examination = Examination.objects.create(
    student=user,
    part='part_a',
    exam_type='mock',
    status='in_progress',
    start_time=start_time,
    end_time=end_time,
    time_limit_minutes=120,
    exam_token=os.urandom(32).hex()[:64],
)

print(f'Exam created: {examination.id}')
print(f'Part: {examination.part}')
print(f'Status: {examination.status}')
print(f'Start time: {examination.start_time}')
print(f'End time: {examination.end_time}')
print(f'Duration: {examination.time_limit_minutes} minutes')
print(f'Exam token: {examination.exam_token}')
remaining = (examination.end_time - tz.now()).seconds
print(f'Time remaining: {remaining} seconds')

# Test the examination status
exam = Examination.objects.filter(student=user, part='part_a').first()
print(f'\nExam from DB: {exam.id if exam else "None"}')
print(f'Status from DB: {exam.status if exam else "None"}')
print(f'Time remaining from DB: {(exam.end_time - tz.now()).seconds if exam and exam.end_time else "N/A"}')