import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from users.models import User

# Create admin first (simulating setUp)
admin = User.objects.create_superuser(
    username='admin',
    email='admin@nsct.edu',
    password='testpass123',
)
admin.role = 'super_admin'
admin.save(update_fields=['role'])
print('Admin created:', admin.username, 'role:', admin.role, 'student_id:', admin.student_id)

# Now try to create a student
try:
    student = User.objects.create_user(
        username='student', email='student@nsct.edu',
        password='testpass123', role='student'
    )
    print('Student created:', student.username, 'role:', student.role, 'student_id:', student.student_id)
except Exception as e:
    print('Error creating student:', e)

# Check all users
print()
print('All users:')
for u in User.objects.all():
    print('  ', u.username, 'role=', u.role, ', student_id=', u.student_id)

# Clean up
admin.delete()