import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from users.models import User
from exams.models import Examination
import django.utils.timezone as tz

# Get the test student
user = User.objects.get(username='teststudent')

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

print(f'Exam ID: {examination.id}')
print(f'Start time: {examination.start_time}')
print(f'End time: {examination.end_time}')

# Test status check
now = tz.now()
time_remaining = (examination.end_time - now).seconds
is_expired = now >= examination.end_time

print(f'\nCurrent time: {now}')
print(f'Time remaining (seconds): {time_remaining}')
print(f'Is expired: {is_expired}')
print(f'Is active: {examination.is_active}')

# Test with future time - exam should be active
future_start = tz.now() + tz.timedelta(minutes=5)
future_end = future_start + tz.timedelta(minutes=120)
examination2 = Examination.objects.create(
    student=user,
    part='part_a',
    exam_type='mock',
    status='pending',
    start_time=future_start,
    end_time=future_end,
    time_limit_minutes=120,
)

print(f'\nFuture exam:')
print(f'  Start: {examination2.start_time}')
print(f'  End: {examination2.end_time}')
print(f'  Is active now: {examination2.is_active}')
print(f'  Is expired now: {tz.now() >= examination2.end_time}')

# Test the ExamTimer service logic
class ExamTimer:
    def __init__(self, examination_id, start_time, duration_minutes):
        self.examination_id = examination_id
        self.start_time = start_time
        self.duration_minutes = duration_minutes
        self.end_time = start_time + tz.timedelta(minutes=duration_minutes)
    
    @property
    def time_remaining(self):
        now = tz.now()
        elapsed = now - self.start_time
        remaining = self.end_time - now
        if remaining.total_seconds() < 0:
            return timedelta(0)
        return max(tz.timedelta(0), remaining)
    
    @property
    def is_expired(self):
        return tz.now() >= self.end_time

timer = ExamTimer(examination.id, start_time, 120)
print(f'\nExamTimer test:')
print(f'  time_remaining: {timer.time_remaining}')
print(f'  is_expired: {timer.is_expired}')

# Test with expired timer
timer2 = ExamTimer(examination2.id, future_start, 120)
print(f'  Future timer - is_expired: {timer2.is_expired}')
print(f'  Future timer - time_remaining: {timer2.time_remaining}')