"""
Tasks de Celery para tareas programadas
Archivo: automation/tasks.py
"""
from celery import shared_task
from django.utils import timezone
from .models import ScheduledPost, ChatFeedback
from django.utils.timezone import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task
def publish_scheduled_posts_task():
    """
    Task de Celery para publicar posts programados
    Se ejecuta cada 5 minutos según la configuración en celery.py
    """
    now = timezone.now()
    pending_posts = ScheduledPost.objects.filter(
        scheduled_for__lte=now,
        status='pending'
    )
    
    if not pending_posts.exists():
        logger.info("✅ No hay posts pendientes de publicación")
        return {
            'published': 0,
            'failed': 0,
            'message': 'No hay posts pendientes'
        }
    
    published_count = 0
    failed_count = 0
    
    for post in pending_posts:
        try:
            # Importar aquí para evitar circular imports
            from .services import (
                create_instagram_post,
                create_instagram_carousel,
                create_instagram_reel,
                create_instagram_story
            )
            
            content = post.content
            content_type = post.content_type
            
            # Publicar según tipo de contenido
            if content_type == 'post':
                result = create_instagram_post(
                    content.get('image_url'),
                    content.get('caption', '')
                )
            elif content_type == 'carousel':
                result = create_instagram_carousel(
                    content.get('media_urls', []),
                    content.get('caption', '')
                )
            elif content_type == 'reel':
                result = create_instagram_reel(
                    content.get('video_url'),
                    content.get('caption', '')
                )
            elif content_type == 'story':
                result = create_instagram_story(
                    content.get('media_url'),
                    content.get('media_type', 'image')
                )
            else:
                result = {'error': f'Tipo de contenido desconocido: {content_type}'}
            
            if 'error' in result:
                # Marcar como fallido
                post.status = 'failed'
                post.error_message = result.get('error', 'Error desconocido')
                post.save()
                failed_count += 1
                logger.error(f"❌ Fallo al publicar post {post.id}: {result.get('error')}")
            else:
                # Marcar como publicado
                post.status = 'published'
                post.published_at = timezone.now()
                post.save()
                published_count += 1
                logger.info(f"✅ Post {post.id} ({content_type}) publicado exitosamente")
        
        except Exception as e:
            post.status = 'failed'
            post.error_message = str(e)
            post.save()
            failed_count += 1
            logger.error(f"❌ Error al publicar post {post.id}: {str(e)}")
    
    result_msg = {
        'published': published_count,
        'failed': failed_count,
        'total': published_count + failed_count,
        'message': f'Publicados: {published_count}, Fallidos: {failed_count}'
    }
    
    logger.info(f"📊 Resumen: {result_msg}")
    return result_msg


@shared_task
def cleanup_old_feedbacks():
    """
    Task de Celery para limpiar feedbacks antiguos (más de 30 días)
    Se ejecuta diariamente a las 2 AM
    """
    thirty_days_ago = timezone.now() - timedelta(days=30)
    
    old_feedbacks = ChatFeedback.objects.filter(
        created_at__lt=thirty_days_ago,
        processed=True
    )
    
    count = old_feedbacks.count()
    old_feedbacks.delete()
    
    logger.info(f"🗑️ Feedbacks antiguos eliminados: {count}")
    
    return {
        'deleted': count,
        'message': f'{count} feedbacks antiguos eliminados'
    }
