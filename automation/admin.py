from django.contrib import admin
from .models import ScheduledPost, InstagramMessage

@admin.register(InstagramMessage)
class InstagramMessageAdmin(admin.ModelAdmin):
    list_display = ['sender_username', 'message_text_short', 'status', 'received_at', 'is_simulation']
    list_filter = ['status', 'is_simulation', 'received_at']
    search_fields = ['sender_username', 'sender_igsid', 'message_text', 'ai_response']
    readonly_fields = ['sender_igsid', 'message_text', 'message_id', 'received_at', 'ai_response', 'webhook_payload']
    
    def message_text_short(self, obj):
        return obj.message_text[:50] + "..." if len(obj.message_text) > 50 else obj.message_text
    message_text_short.short_description = "Mensaje"

@admin.register(ScheduledPost)
class ScheduledPostAdmin(admin.ModelAdmin):
    list_display = ['caption', 'scheduled_time']
