from .models import ActivityLog, AccountMetrics, PostMetrics, InteractionHeatmap, GrowthAnalysis
from automation.services import (
    get_page_metadata, 
    get_account_insights, 
    get_media_insights,
    InstagramService
)
from datetime import datetime, timedelta, date
from django.utils import timezone
from django.db.models import Sum, Avg

def log_action(action, details=""):
    ActivityLog.objects.create(action=action, details=details)
    print(f"✅ Acción registrada: {action}")


# ========== RECOLECCIÓN DE MÉTRICAS ==========

def collect_account_metrics():
    """
    Recolectar métricas de la cuenta y guardarlas en la BD
    Se debe ejecutar diariamente (por ejemplo, via cron job o tarea programada)
    """
    print("📊 Iniciando recolección de métricas de cuenta...")
    
    try:
        # Obtener metadata de la página
        metadata = get_page_metadata()
        if 'error' in metadata:
            print(f"❌ Error obteniendo metadata: {metadata['error']}")
            return False
        
        # Obtener insights de la cuenta (últimas 24h)
        insights = get_account_insights(period='day')
        if 'error' in insights:
            print(f"❌ Error obteniendo insights: {insights['error']}")
            insights = {'data': []}
        
        # Procesar insights en un diccionario
        insights_dict = {}
        for metric in insights.get('data', []):
            metric_name = metric.get('name')
            values = metric.get('values', [])
            if values:
                insights_dict[metric_name] = values[0].get('value', 0)
        
        # Calcular crecimiento de seguidores
        today = date.today()
        yesterday_metrics = AccountMetrics.objects.filter(date=today - timedelta(days=1)).first()
        followers_growth = 0
        if yesterday_metrics:
            followers_growth = metadata.get('followers_count', 0) - yesterday_metrics.followers_count
        
        # Calcular tasa de engagement
        followers = metadata.get('followers_count', 1)
        impressions = insights_dict.get('impressions', 0)
        engagement_rate = (impressions / followers * 100) if followers > 0 else 0
        
        # Crear o actualizar métrica del día
        metric, created = AccountMetrics.objects.update_or_create(
            date=today,
            defaults={
                'followers_count': metadata.get('followers_count', 0),
                'following_count': metadata.get('follows_count', 0),
                'media_count': metadata.get('media_count', 0),
                'impressions': insights_dict.get('impressions', 0),
                'reach': insights_dict.get('reach', 0),
                'profile_views': insights_dict.get('profile_views', 0),
                'website_clicks': insights_dict.get('website_clicks', 0),
                'email_contacts': insights_dict.get('email_contacts', 0),
                'phone_calls': insights_dict.get('phone_call_clicks', 0),
                'text_messages': insights_dict.get('text_message_clicks', 0),
                'get_directions_clicks': insights_dict.get('get_directions_clicks', 0),
                'followers_growth': followers_growth,
                'engagement_rate': engagement_rate,
            }
        )
        
        action = "creada" if created else "actualizada"
        print(f"✅ Métrica de cuenta {action}: {metric}")
        log_action("collect_account_metrics", f"Métricas recolectadas: {followers} seguidores, {impressions} impresiones")
        
        return True
        
    except Exception as e:
        print(f"❌ Error recolectando métricas de cuenta: {e}")
        log_action("collect_account_metrics_error", str(e))
        return False


def collect_post_metrics(limit=25):
    """
    Recolectar métricas de posts recientes
    Se debe ejecutar periódicamente (cada 6-12 horas)
    
    Args:
        limit: Número de posts recientes a analizar
    """
    print(f"📈 Iniciando recolección de métricas de posts (últimos {limit})...")
    
    try:
        # Obtener lista de posts
        service = InstagramService()
        media_list = service.get_media_list(limit=limit)
        
        if not media_list or 'data' not in media_list:
            print("❌ No se pudieron obtener posts")
            return False
        
        posts_processed = 0
        
        for media in media_list['data']:
            media_id = media.get('id')
            
            # Obtener insights del post
            insights = get_media_insights(media_id)
            insights_dict = {}
            
            if insights and 'data' in insights:
                for metric in insights['data']:
                    metric_name = metric.get('name')
                    values = metric.get('values', [])
                    if values:
                        insights_dict[metric_name] = values[0].get('value', 0)
            
            # Obtener metadata de la cuenta para calcular engagement
            metadata = get_page_metadata()
            followers_count = metadata.get('followers_count', 1)
            
            # Calcular engagement rate
            likes = insights_dict.get('likes', 0)
            comments = insights_dict.get('comments', 0)
            shares = insights_dict.get('shares', 0)
            saves = insights_dict.get('saved', 0)
            total_engagement = likes + comments + shares + saves
            engagement_rate = (total_engagement / followers_count * 100) if followers_count > 0 else 0
            
            # Crear o actualizar métrica del post
            post_metric, created = PostMetrics.objects.update_or_create(
                media_id=media_id,
                defaults={
                    'media_type': media.get('media_type', 'IMAGE'),
                    'caption': media.get('caption', '')[:500],
                    'permalink': media.get('permalink', ''),
                    'thumbnail_url': media.get('media_url', ''),
                    'published_at': datetime.fromisoformat(media.get('timestamp', '').replace('Z', '+00:00')),
                    'likes': likes,
                    'comments': comments,
                    'shares': shares,
                    'saves': saves,
                    'impressions': insights_dict.get('impressions', 0),
                    'reach': insights_dict.get('reach', 0),
                    'video_views': insights_dict.get('video_views', 0),
                    'engagement_rate': engagement_rate,
                }
            )
            
            posts_processed += 1
            action = "creado" if created else "actualizado"
            print(f"✅ Post {action}: {media_id} - {engagement_rate:.2f}% engagement")
        
        log_action("collect_post_metrics", f"{posts_processed} posts procesados")
        print(f"✅ Recolección completada: {posts_processed} posts procesados")
        
        return True
        
    except Exception as e:
        print(f"❌ Error recolectando métricas de posts: {e}")
        log_action("collect_post_metrics_error", str(e))
        return False


def update_interaction_heatmap(day_of_week, hour, interaction_type='like'):
    """
    Actualizar mapa de calor de interacciones
    Llamar esta función cada vez que se registre una interacción
    
    Args:
        day_of_week: 0-6 (Lunes-Domingo)
        hour: 0-23
        interaction_type: 'like', 'comment', 'message', 'story_mention'
    """
    heatmap, created = InteractionHeatmap.objects.get_or_create(
        day_of_week=day_of_week,
        hour=hour
    )
    
    heatmap.total_interactions += 1
    
    if interaction_type == 'like':
        heatmap.likes_count += 1
    elif interaction_type == 'comment':
        heatmap.comments_count += 1
    elif interaction_type == 'message':
        heatmap.messages_count += 1
    elif interaction_type == 'story_mention':
        # Guardar menciones en historias (usamos messages_count como contador general)
        heatmap.messages_count += 1
    
    heatmap.save()
    print(f"📊 Heatmap actualizado: día {day_of_week}, hora {hour}, tipo {interaction_type}")


def calculate_growth_analysis(period_type='weekly'):
    """
    Calcular análisis de crecimiento para un período
    
    Args:
        period_type: 'daily', 'weekly', 'monthly'
    """
    print(f"📈 Calculando análisis de crecimiento {period_type}...")
    
    try:
        today = date.today()
        
        if period_type == 'weekly':
            start_date = today - timedelta(days=7)
        elif period_type == 'monthly':
            start_date = today - timedelta(days=30)
        else:  # daily
            start_date = today - timedelta(days=1)
        
        # Obtener métricas del inicio y final del período
        start_metrics = AccountMetrics.objects.filter(date=start_date).first()
        end_metrics = AccountMetrics.objects.filter(date=today).first()
        
        if not start_metrics or not end_metrics:
            print("❌ No hay suficientes datos para calcular crecimiento")
            return False
        
        # Calcular crecimiento de seguidores
        followers_growth = end_metrics.followers_count - start_metrics.followers_count
        followers_growth_percentage = (followers_growth / start_metrics.followers_count * 100) if start_metrics.followers_count > 0 else 0
        
        # Sumar métricas del período
        period_metrics = AccountMetrics.objects.filter(
            date__gte=start_date,
            date__lte=today
        ).aggregate(
            total_impressions=Sum('impressions'),
            total_reach=Sum('reach'),
            avg_engagement=Avg('engagement_rate')
        )
        
        # Sumar engagement de posts en el período
        posts_in_period = PostMetrics.objects.filter(
            published_at__gte=start_date,
            published_at__lte=today
        ).aggregate(
            total_likes=Sum('likes'),
            total_comments=Sum('comments'),
            total_saves=Sum('saves'),
            total_shares=Sum('shares')
        )
        
        # Crear análisis
        analysis, created = GrowthAnalysis.objects.update_or_create(
            period_type=period_type,
            start_date=start_date,
            end_date=today,
            defaults={
                'followers_start': start_metrics.followers_count,
                'followers_end': end_metrics.followers_count,
                'followers_growth': followers_growth,
                'followers_growth_percentage': followers_growth_percentage,
                'total_likes': posts_in_period.get('total_likes', 0) or 0,
                'total_comments': posts_in_period.get('total_comments', 0) or 0,
                'total_saves': posts_in_period.get('total_saves', 0) or 0,
                'total_shares': posts_in_period.get('total_shares', 0) or 0,
                'total_impressions': period_metrics.get('total_impressions', 0) or 0,
                'total_reach': period_metrics.get('total_reach', 0) or 0,
                'avg_engagement_rate': period_metrics.get('avg_engagement', 0) or 0,
            }
        )
        
        action = "creado" if created else "actualizado"
        print(f"✅ Análisis de crecimiento {action}: {analysis}")
        log_action("calculate_growth_analysis", f"{period_type}: {followers_growth:+d} seguidores ({followers_growth_percentage:+.2f}%)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error calculando análisis de crecimiento: {e}")
        log_action("calculate_growth_analysis_error", str(e))
        return False


def collect_all_metrics():
    """
    Función principal para recolectar todas las métricas
    Ejecutar esta función periódicamente (recomendado: cada 6 horas)
    """
    print("🚀 Iniciando recolección completa de métricas...")
    
    # Recolectar métricas de cuenta
    account_success = collect_account_metrics()
    
    # Recolectar métricas de posts
    posts_success = collect_post_metrics(limit=25)
    
    # Calcular análisis de crecimiento
    growth_success = calculate_growth_analysis(period_type='weekly')
    
    if account_success and posts_success:
        print("✅ Recolección completa exitosa")
        log_action("collect_all_metrics", "Recolección completa exitosa")
        return True
    else:
        print("⚠️ Recolección completada con algunos errores")
        return False


# ========== PROCESAMIENTO DE WEBHOOKS DE MÉTRICAS ==========

def process_story_insights_webhook(webhook_data):
    """
    Procesar webhook de story_insights enviado por Instagram
    
    Args:
        webhook_data: Diccionario con los datos del webhook
        
    Ejemplo de webhook_data:
    {
        "field": "story_insights",
        "value": {
            "media_id": "17887498072083520",
            "impressions": 444,
            "reach": 44,
            "taps_forward": 4,
            "taps_back": 3,
            "exits": 3,
            "replies": 0
        }
    }
    """
    print("📊 Procesando webhook de story_insights...")
    
    try:
        field = webhook_data.get('field')
        value = webhook_data.get('value', {})
        
        if field != 'story_insights':
            print(f"⚠️ Campo no reconocido: {field}")
            return False
        
        # Extraer métricas
        media_id = value.get('media_id')
        impressions = value.get('impressions', 0)
        reach = value.get('reach', 0)
        taps_forward = value.get('taps_forward', 0)
        taps_back = value.get('taps_back', 0)
        exits = value.get('exits', 0)
        replies = value.get('replies', 0)
        
        if not media_id:
            print("❌ No se encontró media_id en el webhook")
            return False
        
        print(f"📈 Historia ID: {media_id}")
        print(f"   👁️ Impresiones: {impressions}")
        print(f"   📍 Alcance: {reach}")
        print(f"   ➡️ Taps adelante: {taps_forward}")
        print(f"   ⬅️ Taps atrás: {taps_back}")
        print(f"   🚪 Salidas: {exits}")
        print(f"   💬 Respuestas: {replies}")
        
        # Calcular engagement
        total_interactions = taps_forward + taps_back + replies
        engagement_rate = (total_interactions / reach * 100) if reach > 0 else 0
        
        # Crear o actualizar métrica de la historia
        story_metric, created = PostMetrics.objects.update_or_create(
            media_id=media_id,
            defaults={
                'media_type': 'STORY',
                'impressions': impressions,
                'reach': reach,
                'taps_forward': taps_forward,
                'taps_back': taps_back,
                'exits': exits,
                'replies': replies,
                'engagement_rate': engagement_rate,
                'published_at': timezone.now(),
                'caption': f'Historia {media_id[:8]}...',
                'permalink': f'https://www.instagram.com/stories/{media_id}/',
            }
        )
        
        action = "creada" if created else "actualizada"
        print(f"✅ Métrica de historia {action}: {story_metric}")
        log_action("process_story_insights_webhook", f"Historia {media_id}: {impressions} impresiones, {reach} alcance")
        
        # Actualizar mapa de calor si hay respuestas
        if replies > 0:
            now = timezone.now()
            update_interaction_heatmap(
                day_of_week=now.weekday(),
                hour=now.hour,
                interaction_type='comment'
            )
        
        return True
        
    except Exception as e:
        print(f"❌ Error procesando webhook de story_insights: {e}")
        log_action("process_story_insights_webhook_error", str(e))
        return False


def process_metrics_webhook(webhook_payload):
    """
    Procesar cualquier webhook de métricas de Instagram
    
    Args:
        webhook_payload: Payload completo del webhook
        
    Ejemplo:
    {
        "object": "instagram",
        "entry": [
            {
                "id": "0",
                "time": 1760619616,
                "changes": [
                    {
                        "field": "story_insights",
                        "value": {...}
                    }
                ]
            }
        ]
    }
    """
    print("🔔 Procesando webhook de métricas de Instagram...")
    
    try:
        object_type = webhook_payload.get('object')
        
        if object_type != 'instagram':
            print(f"⚠️ Tipo de objeto no reconocido: {object_type}")
            return False
        
        entries = webhook_payload.get('entry', [])
        
        for entry in entries:
            changes = entry.get('changes', [])
            
            for change in changes:
                field = change.get('field')
                
                print(f"📊 Procesando cambio: {field}")
                
                if field == 'story_insights':
                    success = process_story_insights_webhook(change)
                    if success:
                        print(f"✅ Story insights procesado exitosamente")
                elif field == 'comments':
                    print(f"💬 Comentario detectado (procesamiento pendiente)")
                    # Aquí puedes agregar lógica para comentarios
                elif field == 'mentions':
                    print(f"📢 Mención detectada (procesamiento pendiente)")
                    # Aquí puedes agregar lógica para menciones
                else:
                    print(f"⚠️ Campo no reconocido: {field}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error procesando webhook de métricas: {e}")
        log_action("process_metrics_webhook_error", str(e))
        return False
