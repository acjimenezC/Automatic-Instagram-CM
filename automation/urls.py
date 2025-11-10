from django.urls import path
from . import views

urlpatterns = [
    path("", views.ngrok_status, name="ngrok_status"),
    path("webhook/", views.webhook_verify, name="webhook_verify"),
    path("webhook/events/", views.webhook_events, name="webhook_events"),
    path("test-connection/", views.test_instagram_connection, name="test_connection"),
    
    # Panel de chat
    path("chat/", views.chat_panel, name="chat_panel"),
    path("chat/feedback/", views.chat_feedback, name="chat_feedback"),
    path("chat/regenerate/<int:message_id>/", views.regenerate_response, name="regenerate_response"),
    path("chat/approve/<int:message_id>/", views.approve_message, name="approve_message"),
    path("chat/reject/<int:message_id>/", views.reject_message, name="reject_message"),
    path("chat/toggle-simulation/", views.toggle_simulation_mode, name="toggle_simulation"),
    
    # Simulador de chat interactivo
    path("simulator/", views.chat_simulator, name="chat_simulator"),
    path("simulator/send/", views.chat_send_message, name="chat_send_message"),

    # Gestión de publicaciones
    path("create-post/", views.create_post_view, name="create_post"),
    path("publish/", views.publish_content, name="publish_content"),
    path("generate-with-gemini/", views.generate_with_gemini, name="generate_with_gemini"),
]
