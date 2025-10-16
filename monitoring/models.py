from django.db import models
from django.utils import timezone

class ActivityLog(models.Model):
    action = models.CharField(max_length=50)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.action} - {self.timestamp}"


class AccountMetrics(models.Model):
    """Métricas diarias de la cuenta de Instagram"""
    
    # Fecha de recolección
    collected_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de recolección")
    date = models.DateField(verbose_name="Fecha de la métrica")
    
    # Seguidores y alcance
    followers_count = models.IntegerField(default=0, verbose_name="Seguidores")
    following_count = models.IntegerField(default=0, verbose_name="Siguiendo")
    media_count = models.IntegerField(default=0, verbose_name="Publicaciones")
    
    # Engagement
    impressions = models.IntegerField(default=0, verbose_name="Impresiones")
    reach = models.IntegerField(default=0, verbose_name="Alcance")
    profile_views = models.IntegerField(default=0, verbose_name="Vistas de perfil")
    
    # Interacciones
    website_clicks = models.IntegerField(default=0, verbose_name="Clicks en sitio web")
    email_contacts = models.IntegerField(default=0, verbose_name="Contactos por email")
    phone_calls = models.IntegerField(default=0, verbose_name="Llamadas telefónicas")
    text_messages = models.IntegerField(default=0, verbose_name="Mensajes de texto")
    get_directions_clicks = models.IntegerField(default=0, verbose_name="Clicks en direcciones")
    
    # Crecimiento calculado
    followers_growth = models.IntegerField(default=0, verbose_name="Crecimiento de seguidores")
    engagement_rate = models.FloatField(default=0.0, verbose_name="Tasa de engagement")
    
    class Meta:
        ordering = ['-date']
        verbose_name = "Métrica de cuenta"
        verbose_name_plural = "Métricas de cuenta"
        unique_together = ['date']
    
    def __str__(self):
        return f"Métricas {self.date} - {self.followers_count} seguidores"


class PostMetrics(models.Model):
    """Métricas de posts individuales"""
    
    MEDIA_TYPES = [
        ('IMAGE', 'Imagen'),
        ('VIDEO', 'Video'),
        ('CAROUSEL_ALBUM', 'Carrusel'),
        ('REELS', 'Reel'),
        ('STORY', 'Historia'),
    ]
    
    # Identificación del post
    media_id = models.CharField(max_length=200, unique=True, verbose_name="ID del media")
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES, verbose_name="Tipo de contenido")
    caption = models.TextField(blank=True, null=True, verbose_name="Caption")
    permalink = models.URLField(verbose_name="URL del post")
    thumbnail_url = models.URLField(blank=True, null=True, verbose_name="URL de miniatura")
    
    # Fecha de publicación
    published_at = models.DateTimeField(verbose_name="Fecha de publicación")
    collected_at = models.DateTimeField(auto_now_add=True, verbose_name="Última actualización")
    
    # Métricas de engagement
    likes = models.IntegerField(default=0, verbose_name="Likes")
    comments = models.IntegerField(default=0, verbose_name="Comentarios")
    shares = models.IntegerField(default=0, verbose_name="Compartidos")
    saves = models.IntegerField(default=0, verbose_name="Guardados")
    
    # Alcance e impresiones
    impressions = models.IntegerField(default=0, verbose_name="Impresiones")
    reach = models.IntegerField(default=0, verbose_name="Alcance")
    
    # Video específico
    video_views = models.IntegerField(default=0, verbose_name="Reproducciones")
    
    # Métricas específicas de historias
    taps_forward = models.IntegerField(default=0, verbose_name="Taps adelante")
    taps_back = models.IntegerField(default=0, verbose_name="Taps atrás")
    exits = models.IntegerField(default=0, verbose_name="Salidas")
    replies = models.IntegerField(default=0, verbose_name="Respuestas")
    
    # Calculados
    engagement_rate = models.FloatField(default=0.0, verbose_name="Tasa de engagement")
    
    class Meta:
        ordering = ['-published_at']
        verbose_name = "Métrica de post"
        verbose_name_plural = "Métricas de posts"
    
    def __str__(self):
        return f"{self.media_type} - {self.published_at.strftime('%d/%m/%Y')}"
    
    def calculate_engagement_rate(self, followers_count):
        """Calcular tasa de engagement"""
        if followers_count > 0:
            total_engagement = self.likes + self.comments + self.shares + self.saves
            self.engagement_rate = (total_engagement / followers_count) * 100
            self.save()


class InteractionHeatmap(models.Model):
    """Mapa de calor de interacciones por día y hora"""
    
    DAYS_OF_WEEK = [
        (0, 'Lunes'),
        (1, 'Martes'),
        (2, 'Miércoles'),
        (3, 'Jueves'),
        (4, 'Viernes'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]
    
    # Día y hora
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK, verbose_name="Día de la semana")
    hour = models.IntegerField(verbose_name="Hora del día (0-23)")
    
    # Contadores de interacción
    total_interactions = models.IntegerField(default=0, verbose_name="Total de interacciones")
    likes_count = models.IntegerField(default=0, verbose_name="Likes")
    comments_count = models.IntegerField(default=0, verbose_name="Comentarios")
    messages_count = models.IntegerField(default=0, verbose_name="Mensajes")
    
    # Metadata
    last_updated = models.DateTimeField(auto_now=True, verbose_name="Última actualización")
    
    class Meta:
        ordering = ['day_of_week', 'hour']
        unique_together = ['day_of_week', 'hour']
        verbose_name = "Mapa de calor de interacciones"
        verbose_name_plural = "Mapas de calor de interacciones"
    
    def __str__(self):
        return f"{self.get_day_of_week_display()} - {self.hour}:00"


class GrowthAnalysis(models.Model):
    """Análisis de crecimiento semanal/mensual"""
    
    PERIOD_TYPES = [
        ('daily', 'Diario'),
        ('weekly', 'Semanal'),
        ('monthly', 'Mensual'),
    ]
    
    # Período
    period_type = models.CharField(max_length=10, choices=PERIOD_TYPES, verbose_name="Tipo de período")
    start_date = models.DateField(verbose_name="Fecha de inicio")
    end_date = models.DateField(verbose_name="Fecha de fin")
    
    # Crecimiento de seguidores
    followers_start = models.IntegerField(verbose_name="Seguidores al inicio")
    followers_end = models.IntegerField(verbose_name="Seguidores al final")
    followers_growth = models.IntegerField(verbose_name="Crecimiento neto")
    followers_growth_percentage = models.FloatField(verbose_name="Porcentaje de crecimiento")
    
    # Engagement
    total_likes = models.IntegerField(default=0, verbose_name="Total de likes")
    total_comments = models.IntegerField(default=0, verbose_name="Total de comentarios")
    total_saves = models.IntegerField(default=0, verbose_name="Total de guardados")
    total_shares = models.IntegerField(default=0, verbose_name="Total de compartidos")
    
    # Alcance e impresiones
    total_impressions = models.IntegerField(default=0, verbose_name="Total de impresiones")
    total_reach = models.IntegerField(default=0, verbose_name="Total de alcance")
    
    # Calculado
    avg_engagement_rate = models.FloatField(default=0.0, verbose_name="Tasa promedio de engagement")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de análisis")
    
    class Meta:
        ordering = ['-end_date']
        verbose_name = "Análisis de crecimiento"
        verbose_name_plural = "Análisis de crecimiento"
    
    def __str__(self):
        return f"{self.get_period_type_display()} - {self.start_date} a {self.end_date}"
