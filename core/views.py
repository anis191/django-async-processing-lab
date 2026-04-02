# core/views.py
from django.http import JsonResponse
from django.shortcuts import render
from celery.result import AsyncResult
from .tasks import send_welcome_email
import time

def email_demo(request):
    return render(request, 'email_demo.html')


def send_email_async(request):
    start = time.time()
    task = send_welcome_email.delay("test@example.com", "User")
    response_time = time.time() - start

    return JsonResponse({
        "task_id": task.id,
        "status": "started",
        "response_time": f"{response_time:.2f}"   # ← Instant response time
    })


def task_status(request, task_id):
    result = AsyncResult(task_id)
    response = {
        "status": result.status,
        "ready": result.ready(),
    }
    
    if result.ready() and result.result:
        # Get the result from the task (which now includes timing if we add it)
        task_result = result.result
        response["result"] = task_result
        # We will calculate total task time in the task itself
    return JsonResponse(response)


def send_email_sync(request):
    start = time.time()
    result = send_welcome_email("test@example.com", "User")  # runs synchronously
    duration = time.time() - start

    return JsonResponse({
        "mode": "SYNCHRONOUS",
        "time_taken": f"{duration:.2f} seconds",
        "result": result,
        "note": "User had to wait the full time"
    })