"""
Comando de Django para recolectar métricas de Instagram

Uso:
    python manage.py collect_metrics

Este comando recolecta métricas de cuenta y posts desde la API de Instagram
y las guarda en la base de datos para análisis posterior.

Se puede ejecutar manualmente o programarse como tarea periódica (cron job).
"""

from django.core.management.base import BaseCommand
from monitoring.services import collect_all_metrics


class Command(BaseCommand):
    help = 'Recolecta métricas de Instagram y las guarda en la base de datos'

    def add_arguments(self, parser):
        parser.add_argument(
            '--account-only',
            action='store_true',
            help='Recolectar solo métricas de cuenta (no posts)',
        )
        parser.add_argument(
            '--posts-only',
            action='store_true',
            help='Recolectar solo métricas de posts (no cuenta)',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🚀 Iniciando recolección de métricas...'))

        if options['account_only']:
            from monitoring.services import collect_account_metrics
            self.stdout.write('📊 Recolectando métricas de cuenta...')
            success = collect_account_metrics()
        elif options['posts_only']:
            from monitoring.services import collect_post_metrics
            self.stdout.write('📈 Recolectando métricas de posts...')
            success = collect_post_metrics()
        else:
            self.stdout.write('📊 Recolectando todas las métricas...')
            success = collect_all_metrics()

        if success:
            self.stdout.write(self.style.SUCCESS('✅ Métricas recolectadas exitosamente'))
        else:
            self.stdout.write(self.style.ERROR('❌ Error recolectando métricas'))
