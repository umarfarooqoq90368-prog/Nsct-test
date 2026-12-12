import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT migration FROM django_migrations WHERE app='users' ORDER BY id DESC LIMIT 5")
    rows = cursor.fetchall()
    for row in rows:
        print(row[0])