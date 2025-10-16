from django.db import models
from django.utils import timezone

class ScheduledPost(models.Model):
    caption = models.TextField()
    image_url = models.CharField(max_length=255)
    scheduled_time = models.DateTimeField()

    def __str__(self):
        return f"Post: {self.caption[:20]}"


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
