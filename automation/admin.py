from django.contrib import admin
from .models import ScheduledPost, InstagramMessage, ChatFeedback
from django.utils.html import format_html
from django.utils.safestring import mark_safe

@admin.register(InstagramMessage)
class InstagramMessageAdmin(admin.ModelAdmin):
    list_display = ['sender_username', 'message_text_short', 'status', 'received_at', 'is_simulation', 'ai_response_generated_indicator']
    list_filter = ['status', 'is_simulation', 'received_at', 'ai_response']
    search_fields = ['sender_username', 'sender_igsid', 'message_text', 'ai_response']
    readonly_fields = ['sender_igsid', 'message_text', 'message_id', 'received_at', 'ai_response', 'webhook_payload']
    
    def message_text_short(self, obj):
        return obj.message_text[:50] + "..." if len(obj.message_text) > 50 else obj.message_text
    message_text_short.short_description = "Mensaje"
    
    def ai_response_generated_indicator(self, obj):
        if obj.ai_response:
            return format_html('<span style="color: green; font-weight: bold;">✓ Respondido</span>')
        return format_html('<span style="color: orange; font-weight: bold;">⏳ Pendiente</span>')
    ai_response_generated_indicator.short_description = "Estado"

@admin.register(ScheduledPost)
class ScheduledPostAdmin(admin.ModelAdmin):
    list_display = ['id_short', 'content_type_display', 'caption_short', 'status_display', 'scheduled_for', 'published_at', 'ai_generated_indicator']
    list_filter = ['status', 'content_type', 'scheduled_for', 'created_at', 'ai_generated']
    search_fields = ['id']
    readonly_fields = ['id', 'created_at', 'published_at', 'content_json_display']
    fieldsets = (
        ('Información General', {
            'fields': ('id', 'content_type', 'status', 'created_at')
        }),
        ('Contenido', {
            'fields': ('caption', 'content_json_display', 'content')
        }),
        ('Configuración de IA', {
            'fields': ('ai_generated', 'employment_theme')
        }),
        ('Programación', {
            'fields': ('scheduled_for', 'published_at')
        }),
        ('Errores', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
    )
    
    def id_short(self, obj):
        return str(obj.id)[:8] + "..."
    id_short.short_description = "ID"
    
    def content_type_display(self, obj):
        icons = {
            'post': '📷',
            'carousel': '🎞️',
            'reel': '🎬',
            'story': '📲'
        }
        icon = icons.get(obj.content_type, '📦')
        return format_html('{} <strong>{}</strong>', icon, obj.get_content_type_display())
    content_type_display.short_description = "Tipo"
    
    def caption_short(self, obj):
        caption = obj.caption or "(sin texto)"
        return caption[:50] + "..." if len(caption) > 50 else caption
    caption_short.short_description = "Descripción"
    
    def status_display(self, obj):
        colors = {
            'pending': '#FFA500',      # Naranja
            'published': '#00AA00',    # Verde
            'failed': '#FF0000',       # Rojo
            'scheduled': '#0066CC'     # Azul
        }
        color = colors.get(obj.status, '#999999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_display.short_description = "Estado"
    
    def ai_generated_indicator(self, obj):
        if obj.ai_generated:
            return format_html('<span style="color: green; font-weight: bold;">🤖 IA</span>')
        return format_html('<span style="color: gray;">Manual</span>')
    ai_generated_indicator.short_description = "Origen"
    
    def content_json_display(self, obj):
        import json
        try:
            content_str = json.dumps(obj.content, indent=2, ensure_ascii=False)
            return format_html('<pre>{}</pre>', content_str)
        except:
            return str(obj.content)
    content_json_display.short_description = "Contenido JSON"

@admin.register(ChatFeedback)
class ChatFeedbackAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender_username_display', 'feedback_short', 'processed_indicator', 'created_at']
    list_filter = ['processed', 'created_at', 'message__sender_username']
    search_fields = ['sender_username', 'feedback_text', 'message__message_text']
    readonly_fields = ['id', 'created_at', 'message_display']
    fieldsets = (
        ('Información de Feedback', {
            'fields': ('id', 'message', 'message_display', 'sender_username', 'created_at')
        }),
        ('Contenido del Feedback', {
            'fields': ('feedback_text',)
        }),
        ('Procesamiento', {
            'fields': ('processed',)
        }),
    )
    
    def sender_username_display(self, obj):
        return f"@{obj.sender_username}"
    sender_username_display.short_description = "Usuario"
    
    def feedback_short(self, obj):
        return obj.feedback_text[:50] + "..." if len(obj.feedback_text) > 50 else obj.feedback_text
    feedback_short.short_description = "Feedback"
    
    def processed_indicator(self, obj):
        if obj.processed:
            return format_html('<span style="color: green; font-weight: bold;">✓ Procesado</span>')
        return format_html('<span style="color: orange; font-weight: bold;">⏳ Pendiente</span>')
    processed_indicator.short_description = "Estado"
    
    def message_display(self, obj):
        if obj.message:
            return format_html(
                '<strong>ID:</strong> {}<br/><strong>Usuario:</strong> @{}<br/><strong>Mensaje:</strong> {}',
                obj.message.id,
                obj.message.sender_username,
                obj.message.message_text[:100] + "..." if len(obj.message.message_text) > 100 else obj.message.message_text
            )
        return "N/A"
    message_display.short_description = "Mensaje Asociado"

