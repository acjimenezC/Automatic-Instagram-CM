from django.contrib import admin
from .models import ActivityLog, AccountMetrics, PostMetrics, InteractionHeatmap, GrowthAnalysis

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'timestamp', 'details']
    list_filter = ['action', 'timestamp']
    search_fields = ['action', 'details']
    date_hierarchy = 'timestamp'

@admin.register(AccountMetrics)
class AccountMetricsAdmin(admin.ModelAdmin):
    list_display = ['date', 'followers_count', 'impressions', 'reach', 'engagement_rate', 'followers_growth']
    list_filter = ['date']
    search_fields = ['date']
    date_hierarchy = 'date'
    ordering = ['-date']

@admin.register(PostMetrics)
class PostMetricsAdmin(admin.ModelAdmin):
    list_display = ['media_id', 'media_type', 'published_at', 'likes', 'comments', 'engagement_rate']
    list_filter = ['media_type', 'published_at']
    search_fields = ['media_id', 'caption']
    date_hierarchy = 'published_at'
    ordering = ['-published_at']

@admin.register(InteractionHeatmap)
class InteractionHeatmapAdmin(admin.ModelAdmin):
    list_display = ['day_of_week', 'hour', 'total_interactions', 'likes_count', 'comments_count', 'messages_count']
    list_filter = ['day_of_week']
    ordering = ['day_of_week', 'hour']

@admin.register(GrowthAnalysis)
class GrowthAnalysisAdmin(admin.ModelAdmin):
    list_display = ['period_type', 'start_date', 'end_date', 'followers_growth', 'followers_growth_percentage', 'avg_engagement_rate']
    list_filter = ['period_type', 'start_date']
    date_hierarchy = 'end_date'
    ordering = ['-end_date']
