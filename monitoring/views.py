from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum, Avg, Max, Min
from datetime import datetime, timedelta, date
from .models import AccountMetrics, PostMetrics, InteractionHeatmap, GrowthAnalysis
from .services import collect_all_metrics, collect_account_metrics, collect_post_metrics
import json

def index(request):
    return render(request, 'monitoring/dashboard.html')


def dashboard(request):
    """Dashboard principal de monitoreo"""
    
    # Métricas actuales
    today = date.today()
    latest_metrics = AccountMetrics.objects.filter(date=today).first()
    
    # Si no hay métricas de hoy, obtener las más recientes
    if not latest_metrics:
        latest_metrics = AccountMetrics.objects.first()
    
    # Métricas de ayer para comparación
    yesterday = today - timedelta(days=1)
    yesterday_metrics = AccountMetrics.objects.filter(date=yesterday).first()
    
    # Calcular cambios
    followers_change = 0
    engagement_change = 0
    if yesterday_metrics and latest_metrics:
        followers_change = latest_metrics.followers_count - yesterday_metrics.followers_count
        engagement_change = latest_metrics.engagement_rate - yesterday_metrics.engagement_rate
    
    # Análisis de crecimiento semanal
    weekly_analysis = GrowthAnalysis.objects.filter(period_type='weekly').first()
    
    # Top 5 posts por engagement
    top_posts = PostMetrics.objects.all().order_by('-engagement_rate')[:5]
    
    # Métricas de los últimos 7 días para gráfico
    last_7_days = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        metric = AccountMetrics.objects.filter(date=day).first()
        if metric:
            last_7_days.append({
                'date': day.strftime('%d/%m'),
                'followers': metric.followers_count,
                'impressions': metric.impressions,
                'reach': metric.reach,
                'engagement': round(metric.engagement_rate, 2)
            })
    
    # Mapa de calor de interacciones
    heatmap_data = []
    for day in range(7):
        day_data = []
        for hour in range(24):
            heatmap = InteractionHeatmap.objects.filter(day_of_week=day, hour=hour).first()
            day_data.append(heatmap.total_interactions if heatmap else 0)
        heatmap_data.append(day_data)
    
    # Mejor hora para publicar (mayor interacción)
    best_time = InteractionHeatmap.objects.all().order_by('-total_interactions').first()
    
    context = {
        'latest_metrics': latest_metrics,
        'followers_change': followers_change,
        'engagement_change': engagement_change,
        'weekly_analysis': weekly_analysis,
        'top_posts': top_posts,
        'last_7_days': json.dumps(last_7_days),
        'heatmap_data': json.dumps(heatmap_data),
        'best_time': best_time,
    }
    
    return render(request, 'monitoring/dashboard.html', context)


def collect_metrics_view(request):
    """Vista para recolectar métricas manualmente"""
    if request.method == 'POST':
        success = collect_all_metrics()
        if success:
            return JsonResponse({'success': True, 'message': '✅ Métricas recolectadas exitosamente'})
        else:
            return JsonResponse({'success': False, 'error': 'Error recolectando métricas'})
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)


def analytics_api(request):
    """API para obtener datos de analytics en JSON"""
    
    period = request.GET.get('period', '7')  # días
    days = int(period)
    
    today = date.today()
    start_date = today - timedelta(days=days)
    
    # Obtener métricas del período
    metrics = AccountMetrics.objects.filter(
        date__gte=start_date,
        date__lte=today
    ).order_by('date')
    
    data = {
        'labels': [m.date.strftime('%d/%m') for m in metrics],
        'followers': [m.followers_count for m in metrics],
        'impressions': [m.impressions for m in metrics],
        'reach': [m.reach for m in metrics],
        'engagement': [round(m.engagement_rate, 2) for m in metrics],
    }
    
    return JsonResponse(data)
