import os
os.chdir(r"D:\New folder (2)\Nsct test")
import django
os.environ["DJANGO_SETTINGS_MODULE"] = "backend.settings"
django.setup()

from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%migration%'")
    rows = cursor.fetchall()
    for row in rows:
        print(row[0])
    
    # Check django_migrations columns
    if rows:
        cursor.execute(f"PRAGMA table_info({rows[0][0]})")
        cols = cursor.fetchall()
        print(f"\nColumns for {rows[0][0]}:")
        for col in cols:
            print(col)