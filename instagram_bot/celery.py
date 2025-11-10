"""
Configuración de Celery para ejecutar tareas programadas
Archivo: instagram_bot/celery.py
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'instagram_bot.settings')

app = Celery('instagram_bot')

# Cargar configuración desde Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-descubrir tareas desde aplicaciones
app.autodiscover_tasks()

# Configuración de Celery Beat (scheduler)
app.conf.beat_schedule = {
    # Ejecutar cada 5 minutos
    'publish-scheduled-posts': {
        'task': 'automation.tasks.publish_scheduled_posts_task',
        'schedule': crontab(minute='*/5'),
    },
    # Ejecutar diariamente a las 2 AM
    'cleanup-old-feedbacks': {
        'task': 'automation.tasks.cleanup_old_feedbacks',
        'schedule': crontab(hour=2, minute=0),
    },
}

# Configuración adicional
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
