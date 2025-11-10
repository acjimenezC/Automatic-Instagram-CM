from django.core.management.base import BaseCommand
from django.utils import timezone
from automation.models import ScheduledPost
from automation.services import create_instagram_post, create_instagram_carousel, create_instagram_reel, create_instagram_story

class Command(BaseCommand):
    help = 'Publica todos los posts programados cuya hora ya llegó'

    def handle(self, *args, **options):
        now = timezone.now()
        pending_posts = ScheduledPost.objects.filter(
            scheduled_for__lte=now,
            status='pending'
        )
        
        if not pending_posts.exists():
            self.stdout.write(self.style.SUCCESS("✅ No hay posts pendientes de publicación"))
            return
        
        published_count = 0
        failed_count = 0
        
        for post in pending_posts:
            try:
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
                    self.stdout.write(self.style.ERROR(
                        f"❌ Fallo al publicar post {post.id}: {result.get('error')}"
                    ))
                else:
                    # Marcar como publicado
                    post.status = 'published'
                    post.published_at = timezone.now()
                    post.save()
                    published_count += 1
                    self.stdout.write(self.style.SUCCESS(
                        f"✅ Post {post.id} publicado exitosamente"
                    ))
            
            except Exception as e:
                post.status = 'failed'
                post.error_message = str(e)
                post.save()
                failed_count += 1
                self.stdout.write(self.style.ERROR(
                    f"❌ Error al publicar post {post.id}: {str(e)}"
                ))
        
        self.stdout.write(self.style.SUCCESS(
            f"\n📊 Resumen:\n"
            f"   ✅ Publicados: {published_count}\n"
            f"   ❌ Fallidos: {failed_count}\n"
            f"   Total: {published_count + failed_count}"
        ))
