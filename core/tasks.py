import os
import datetime
import time
import subprocess
import zipfile
from celery import shared_task
from django.conf import settings
from celery.utils.log import get_task_logger
from django.core.mail import send_mail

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

logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_welcome_email(self, user_email, username):
    """Send welcome email and return timing + content"""
    import time
    from django.core.mail import send_mail

    task_start = time.time()                    # ← Start timing here

    time.sleep(5)  # simulate heavy work

    subject = f"Welcome to our platform, {username}!"
    message = f"Hi {username},\n\nThank you for joining us! 🚀\n\nBest regards,\nThe Team"

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email="no-reply@async_lab.com",
            recipient_list=[user_email],
            fail_silently=False,
        )

        task_duration = time.time() - task_start   # ← Calculate actual task time

        email_content = f"""Subject: {subject}
From: no-reply@async_lab.com
To: {user_email}

{message}"""

        logger.info(f"Welcome email SENT to {user_email} in {task_duration:.2f}s")

        return {
            "status": "success",
            "email_content": email_content,
            "to": user_email,
            "subject": subject,
            "task_time": f"{task_duration:.2f} seconds" 
        }

    except Exception as exc:
        logger.error(f"Email failed: {exc}")
        raise self.retry(exc=exc)