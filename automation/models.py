from django.db import models
from django.utils import timezone

class ScheduledPost(models.Model):
    """Modelo para posts programados"""
    CONTENT_TYPES = [
        ('post', 'Post Simple'),
        ('carousel', 'Carrusel'),
        ('reel', 'Reel'),
        ('story', 'Historia'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('published', 'Publicado'),
        ('failed', 'Fallido'),
    ]
    
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='post')
    content = models.JSONField(help_text="Almacena URLs, captions, y otros datos del post")
    ai_generated = models.BooleanField(default=False)
    employment_theme = models.CharField(max_length=100, blank=True, null=True, help_text="Tema de empleo si fue generado con IA")
    
    scheduled_for = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['scheduled_for']
        verbose_name = "Post Programado"
        verbose_name_plural = "Posts Programados"
    
    def __str__(self):
        return f"{self.content_type} - {self.scheduled_for.strftime('%d/%m/%Y %H:%M')}"
    
    def is_due(self):
        """Verifica si ya pasó la hora de publicación"""
        return timezone.now() >= self.scheduled_for and self.status == 'pending'


class InstagramMessage(models.Model):
    """Modelo para almacenar mensajes de Instagram y respuestas del bot"""
    
    # Estados posibles del mensaje
    STATUS_CHOICES = [
        ('pending', 'Pendiente de revisión'),
        ('approved', 'Aprobado para envío'),
        ('sent', 'Enviado a Instagram'),
        ('rejected', 'Rechazado'),
        ('error', 'Error al enviar'),
    ]
    
    # Tipos de interacción
    INTERACTION_TYPES = [
        ('direct_message', 'Mensaje Directo'),
        ('post_comment', 'Comentario en Post'),
        ('story_reply', 'Respuesta a Historia'),
        ('reel_comment', 'Comentario en Reel'),
        ('story_mention', 'Mención en Historia'),
    ]
    
    # Información del mensaje recibido
    sender_igsid = models.CharField(max_length=100, verbose_name="ID del remitente")
    sender_username = models.CharField(max_length=100, blank=True, null=True, verbose_name="Usuario de Instagram")
    message_text = models.TextField(verbose_name="Mensaje recibido")
    message_id = models.CharField(max_length=200, unique=True, verbose_name="ID del mensaje")
    received_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de recepción")
    
    # Tipo de interacción y contexto
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES, default='direct_message', verbose_name="Tipo de interacción")
    media_id = models.CharField(max_length=200, blank=True, null=True, verbose_name="ID del post/historia/reel")
    media_url = models.URLField(blank=True, null=True, verbose_name="URL del contenido")
    
    # Respuesta generada por IA
    ai_response = models.TextField(verbose_name="Respuesta generada por IA")
    edited_response = models.TextField(blank=True, null=True, verbose_name="Respuesta editada manualmente")
    
    # Estado y control
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Estado")
    sent_at = models.DateTimeField(blank=True, null=True, verbose_name="Fecha de envío")
    error_message = models.TextField(blank=True, null=True, verbose_name="Mensaje de error")
    
    # Modo simulación
    is_simulation = models.BooleanField(default=True, verbose_name="Modo simulación (no enviar realmente)")
    
    # Metadata
    webhook_payload = models.JSONField(blank=True, null=True, verbose_name="Payload completo del webhook")
    
    class Meta:
        ordering = ['-received_at']
        verbose_name = "Mensaje de Instagram"
        verbose_name_plural = "Mensajes de Instagram"
    
    def __str__(self):
        return f"{self.sender_username or self.sender_igsid} - {self.message_text[:30]}..."
    
    def get_final_response(self):
        """Retorna la respuesta final (editada o IA)"""
        return self.edited_response if self.edited_response else self.ai_response
    
    def mark_as_sent(self):
        """Marca el mensaje como enviado"""
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save()
    
    def mark_as_error(self, error_msg):
        """Marca el mensaje con error"""
        self.status = 'error'
        self.error_message = error_msg
        self.save()


class ChatFeedback(models.Model):
    """Modelo para almacenar feedback de usuarios sobre respuestas del bot"""
    
    message = models.ForeignKey(InstagramMessage, on_delete=models.CASCADE, related_name='feedbacks')
    sender_username = models.CharField(max_length=255, verbose_name="Usuario que envió feedback")
    feedback_text = models.TextField(verbose_name="Texto del feedback")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    processed = models.BooleanField(default=False, verbose_name="¿Procesado?")
    processed_at = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de procesamiento")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Feedback de Chat"
        verbose_name_plural = "Feedbacks de Chat"
    
    def __str__(self):
        return f"Feedback de {self.sender_username} - {self.created_at.strftime('%d/%m/%Y %H:%M')}"
    
    def mark_as_processed(self):
        """Marca el feedback como procesado"""
        self.processed = True
        self.processed_at = timezone.now()
        self.save()
