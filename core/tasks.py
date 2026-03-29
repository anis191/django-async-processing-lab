import os
import datetime
import subprocess
import zipfile
from celery import shared_task
from django.conf import settings

BACKUP_DIR = os.path.join(settings.BASE_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

@shared_task
def backup_database():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    sql_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.sql")
    zip_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.zip")

    # For SQLite:
    db_path = settings.DATABASES['default']['NAME']
    command = f"sqlite3 {db_path} .dump > {sql_file}"

    subprocess.run(command, shell=True, check=True)

    # Compress to ZIP:
    with zipfile.ZipFile(zip_file, "w", zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(sql_file, os.path.basename(sql_file))
    
    os.remove(sql_file)
    return f"Database backup created: {zip_file}"
