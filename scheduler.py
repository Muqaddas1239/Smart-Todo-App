import os
from datetime import date, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from database import get_connection
from email_service import send_email
from dotenv import load_dotenv

load_dotenv()


def check_reminders():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    today = date.today()
    tomorrow = today + timedelta(days=1)

    cursor.execute("""
        SELECT id, title, description, due_date, priority, reminder_sent
        FROM tasks
        WHERE status = 'Pending'
        AND due_date IS NOT NULL
        AND due_date <= %s
    """, (tomorrow,))

    tasks = cursor.fetchall()

    for task in tasks:
        due_date = task["due_date"]

        if due_date == tomorrow:
            reminder_type = "Upcoming"
        elif due_date == today:
            reminder_type = "Due Today"
        else:
            reminder_type = "Overdue"

        if task["reminder_sent"] == today:
            continue

        subject = f"Smart Todo App - {reminder_type} Task"

        message = f"""
Hello!

You have a task reminder.

Task: {task['title']}
Priority: {task['priority']}
Due Date: {due_date}
Status: {reminder_type}

Description: {task['description'] or 'No description'}

Please check your Smart Todo App.

Regards,
Smart Todo App
"""

        receiver_email = os.getenv("MAIL_USERNAME")

        if send_email(receiver_email, subject, message):
            cursor.execute(
                "UPDATE tasks SET reminder_sent = %s WHERE id = %s",
                (today, task["id"])
            )
            connection.commit()

    cursor.close()
    connection.close()


scheduler = BlockingScheduler()
scheduler.add_job(check_reminders, "interval", minutes=1)

print("Smart Todo reminders are running...")
scheduler.start()