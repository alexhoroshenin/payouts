import os

from celery import Celery
from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("payouts", backend="django-db", broker=settings.CELERY_BROKER_URL)
app.autodiscover_tasks()
app.conf.result_extended = True
app.conf.task_default_queue = "payouts_default_queue"
app.conf.broker_connection_retry = False
