import os
import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from .services import InstagramService, send_instagram_message, reply_to_comment
from .ai_service import generate_reply
from .models import InstagramMessage

VERIFY_TOKEN = "loomy_token_2025"

def webhook_verify(request):
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return HttpResponse(challenge)
        return HttpResponse("Error de verificación", status=403)

def ngrok_status(request):
    return render(request, 'ngrok_info.html', {
        'verify_token': VERIFY_TOKEN,
        'webhook_path': '/automation/webhook/events/',
        'test_path': '/automation/test-connection/',
    })

@csrf_exempt
def webhook_events(request):
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return HttpResponse(challenge)
        return HttpResponse("Error de verificación", status=403)
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            
            print("\n" + "🔔" * 30)
            print("🌐 WEBHOOK POST RECIBIDO DE INSTAGRAM")
            print("🔔" * 30)
            print("📦 PAYLOAD COMPLETO:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            print("=" * 60 + "\n")
            
            if 'entry' in data:
                for entry in data['entry']:
                    if 'changes' in entry:
                        for change in entry['changes']:
                            field = change.get('field')
                            
                            if field == 'messages':
                                process_instagram_change(change['value'])
                            elif field in ['comments', 'live_comments']:
                                process_instagram_comment(change['value'])
                            elif field == 'story_insights':
                                # Procesar métricas de historias
                                print("📊 Detectado webhook de story_insights")
                                from monitoring.services import process_story_insights_webhook
                                process_story_insights_webhook(change)
                            elif field in ['mentions', 'message_reactions']:
                                # Procesar menciones y reacciones
                                print(f"📢 Detectado webhook de {field}")
                                from monitoring.services import process_metrics_webhook
                                process_metrics_webhook(data)
                            else:
                                print(f"⚠️ Campo de webhook no reconocido: {field}")
                    elif 'messaging' in entry:
                        for messaging_event in entry['messaging']:
                            process_messaging_event(messaging_event)
            return JsonResponse({"status": "ok"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return JsonResponse({"error": str(e)}, status=500)
    return HttpResponse("Método no permitido", status=405)

def process_instagram_change(change_value):
    try:
        print("=" * 60)
        print("📥 WEBHOOK RECIBIDO - DATOS COMPLETOS:")
        print("=" * 60)
        print(json.dumps(change_value, indent=2, ensure_ascii=False))
        print("=" * 60)
        
        sender_id = change_value.get('sender', {}).get('id')
        recipient_id = change_value.get('recipient', {}).get('id')
        message_data = change_value.get('message', {})
        message_text = message_data.get('text', '')
        message_id = message_data.get('mid', '')
        
        print(f"\n📨 MENSAJE PROCESADO:")
        print(f"   👤 De (sender): {sender_id}")
        print(f"   🎯 Para (recipient): {recipient_id}")
        print(f"   💬 Texto: {message_text}")
        print(f"   🆔 Message ID: {message_id}\n")
        
        if not message_text:
            print("⚠️ Mensaje sin texto, ignorando...")
            return
            
        print("🤖 Generando respuesta con Gemini...\n")
        try:
            bot_reply = generate_reply(message_text)
            print(f"✅ Gemini respondió: {bot_reply}\n")
        except Exception as e:
            print(f"❌ Error con Gemini: {e}")
            bot_reply = "Hola, gracias por tu mensaje."
            
        if sender_id:
            print(f"📤 Enviando respuesta a {sender_id}...")
            send_instagram_message(sender_id, bot_reply)
    except Exception as e:
        import traceback
        print("❌ ERROR PROCESANDO MENSAJE:")
        print(traceback.format_exc())

def process_instagram_comment(comment_value):
    try:
        print("=" * 60)
        print("💭 COMENTARIO RECIBIDO:")
        print("=" * 60)
        print(json.dumps(comment_value, indent=2, ensure_ascii=False))
        print("=" * 60)
        
        comment_id = comment_value.get('id')
        comment_text = comment_value.get('text', '')
        from_user = comment_value.get('from', {})
        username = from_user.get('username', 'usuario')
        user_id = from_user.get('id', '')
        
        print(f"\n💬 COMENTARIO PROCESADO:")
        print(f"   👤 Usuario: @{username} (ID: {user_id})")
        print(f"   💭 Texto: {comment_text}")
        print(f"   🆔 Comment ID: {comment_id}\n")
        
        if not comment_text:
            print("⚠️ Comentario sin texto, ignorando...")
            return
            
        print("🤖 Generando respuesta con Gemini...\n")
        try:
            prompt = f"Responde a este comentario de Instagram de @{username}: {comment_text}"
            bot_reply = generate_reply(prompt)
            print(f"✅ Gemini generó: {bot_reply}\n")
        except Exception as e:
            print(f"❌ Error con Gemini: {e}")
            responses = [
                f"¡Hola @{username}! Gracias por tu comentario 😊",
                f"Gracias @{username}, te enviaremos más info por DM 💼",
                f"¡Interesante @{username}! Síguenos para más ofertas 🚀"
            ]
            import random
            bot_reply = random.choice(responses)
            print(f"✅ Usando respuesta predefinida: {bot_reply}\n")
        
        if comment_id:
            print(f"📤 Enviando respuesta al comentario {comment_id}...")
            reply_to_comment(comment_id, bot_reply)
            print("✅ Respuesta enviada correctamente\n")
        else:
            print("⚠️ No se pudo obtener comment_id, no se envió respuesta\n")
            
    except Exception as e:
        import traceback
        print("❌ ERROR PROCESANDO COMENTARIO:")
        print(traceback.format_exc())

def process_messaging_event(messaging_event):
    """Procesa eventos de mensajería de Instagram (formato 'messaging')"""
    if 'message' in messaging_event:
        sender_id = messaging_event['sender']['id']
        message_data = messaging_event.get('message', {})
        message_text = message_data.get('text', '')
        message_id = message_data.get('mid', '')
        attachments = message_data.get('attachments', [])
        
        # Detectar tipo de interacción
        interaction_type = 'direct_message'
        media_url = None
        
        # Verificar si es una mención en historia
        if attachments:
            for attachment in attachments:
                if attachment.get('type') == 'story_mention':
                    interaction_type = 'story_mention'
                    media_url = attachment.get('payload', {}).get('url')
                    message_text = f"[Mención en historia]"
                    print(f"\n📱 MENCIÓN EN HISTORIA DETECTADA:")
                    print(f"   👤 De (sender_id/IGSID): {sender_id}")
                    print(f"   🖼️ URL de la historia: {media_url}")
                    break
        
        if not attachments:
            print(f"\n📨 MENSAJE RECIBIDO (messaging format):")
            print(f"   👤 De (sender_id/IGSID): {sender_id}")
            print(f"   💬 Texto: {message_text}\n")
        
        if not message_text and not media_url:
            print("⚠️ Mensaje sin texto ni adjuntos reconocidos, ignorando...")
            return
        if not message_text and not media_url:
            print("⚠️ Mensaje sin texto ni adjuntos reconocidos, ignorando...")
            return
        
        # Verificar si ya existe este mensaje (evitar duplicados)
        if InstagramMessage.objects.filter(message_id=message_id).exists():
            print(f"⚠️ Mensaje {message_id} ya procesado, ignorando...")
            return
            
        print("🤖 Generando respuesta con Gemini...")
        try:
            if interaction_type == 'story_mention':
                prompt = f"Alguien te mencionó en su historia de Instagram. Responde de forma amigable agradeciéndole por la mención."
            else:
                prompt = message_text
            
            bot_reply = generate_reply(prompt)
            print(f"✅ Gemini respondió: {bot_reply}\n")
        except Exception as e:
            print(f"❌ Error con Gemini: {e}")
            if interaction_type == 'story_mention':
                bot_reply = "¡Gracias por mencionarnos en tu historia! 🎉"
            else:
                bot_reply = "Hola, gracias por tu mensaje. ¿En qué puedo ayudarte?"
        
        # GUARDAR EN BASE DE DATOS en lugar de enviar directamente
        print(f"💾 Guardando mensaje en base de datos para revisión...")
        instagram_msg = InstagramMessage.objects.create(
            sender_igsid=sender_id,
            message_text=message_text,
            message_id=message_id,
            ai_response=bot_reply,
            status='pending',
            is_simulation=True,  # Por defecto en modo simulación
            interaction_type=interaction_type,
            media_url=media_url,
            webhook_payload=messaging_event
        )
        print(f"✅ Mensaje guardado con ID: {instagram_msg.id}")
        print(f"📱 Tipo: {interaction_type}")
        print(f"🌐 Revisa en: http://localhost:8080/automation/chat/")
        
        # Actualizar métricas de menciones
        if interaction_type == 'story_mention':
            from monitoring.services import update_interaction_heatmap
            from datetime import datetime
            now = datetime.now()
            update_interaction_heatmap(
                day_of_week=now.weekday(),
                hour=now.hour,
                interaction_type='story_mention'
            )
            print(f"📊 Métrica de mención en historia actualizada")
        
        # NO enviar automáticamente - esperar aprobación del usuario
    elif 'postback' in messaging_event:
        payload = messaging_event.get('postback', {}).get('payload', '')
        print(f"Postback recibido: {payload}")

def test_instagram_connection(request):
    service = InstagramService()
    user_info = service.get_user_info()
    media = service.get_media_list(5)
    conversations = service.get_conversations()
    return JsonResponse({
        "status": "success" if user_info else "error",
        "message": "Test completo de Instagram API",
        "tests": {
            "user_info": user_info,
            "recent_media": media,
            "conversations": conversations,
            "webhook_url": request.build_absolute_uri('/automation/webhook/events/'),
            "verify_token": VERIFY_TOKEN
        }
    })


# ========== NUEVAS VISTAS PARA PANEL DE CHAT SIMULADO ==========

def chat_panel(request):
    """Panel principal de chat - muestra todos los mensajes"""
    messages = InstagramMessage.objects.all().order_by('-received_at')
    
    stats = {
        'total': messages.count(),
        'pending': messages.filter(status='pending').count(),
        'approved': messages.filter(status='approved').count(),
        'sent': messages.filter(status='sent').count(),
        'rejected': messages.filter(status='rejected').count(),
    }
    
    return render(request, 'chat_panel.html', {
        'messages': messages,
        'stats': stats
    })


@csrf_exempt
def approve_message(request, message_id):
    """Aprobar y enviar mensaje (real o simulado)"""
    if request.method == 'POST':
        message = get_object_or_404(InstagramMessage, id=message_id)
        
        # Obtener respuesta editada si existe
        data = json.loads(request.body) if request.body else {}
        edited_text = data.get('edited_response', '')
        if edited_text:
            message.edited_response = edited_text
        
        # Marcar como aprobado
        message.status = 'approved'
        message.save()
        
        # Si NO está en modo simulación, enviar realmente
        if not message.is_simulation:
            try:
                result = send_instagram_message(
                    message.sender_igsid,
                    message.get_final_response()
                )
                if result.get('error'):
                    message.mark_as_error(str(result.get('error')))
                    return JsonResponse({'success': False, 'error': result.get('error')})
                else:
                    message.mark_as_sent()
                    return JsonResponse({'success': True, 'message': 'Mensaje enviado a Instagram'})
            except Exception as e:
                message.mark_as_error(str(e))
                return JsonResponse({'success': False, 'error': str(e)})
        else:
            # Modo simulación: solo marcar como enviado
            message.mark_as_sent()
            return JsonResponse({'success': True, 'message': '✅ Mensaje marcado como enviado (modo simulación)'})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


@csrf_exempt
def reject_message(request, message_id):
    """Rechazar mensaje"""
    if request.method == 'POST':
        message = get_object_or_404(InstagramMessage, id=message_id)
        message.status = 'rejected'
        message.save()
        return JsonResponse({'success': True, 'message': 'Mensaje rechazado'})
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


@csrf_exempt
def toggle_simulation_mode(request):
    """Activar/desactivar modo simulación global"""
    if request.method == 'POST':
        data = json.loads(request.body)
        is_simulation = data.get('is_simulation', True)
        
        # Actualizar todos los mensajes pendientes
        InstagramMessage.objects.filter(status='pending').update(is_simulation=is_simulation)
        
        mode_text = "simulación" if is_simulation else "envío real"
        return JsonResponse({
            'success': True, 
            'message': f'Modo {mode_text} activado',
            'is_simulation': is_simulation
        })
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


# ========== SIMULADOR DE CHAT INTERACTIVO ==========

def chat_simulator(request):
    """Interfaz de chat interactivo para probar el bot"""
    return render(request, 'chat_simulator.html')


@csrf_exempt
def chat_send_message(request):
    """API para enviar mensaje y recibir respuesta de Gemini"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            
            if not user_message:
                return JsonResponse({
                    'success': False,
                    'error': 'Mensaje vacío'
                }, status=400)
            
            # Generar respuesta con Gemini
            try:
                bot_reply = generate_reply(user_message)
            except Exception as e:
                bot_reply = f"Lo siento, hubo un error al generar la respuesta: {str(e)}"
            
            return JsonResponse({
                'success': True,
                'user_message': user_message,
                'bot_reply': bot_reply,
                'timestamp': timezone.now().isoformat()
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'JSON inválido'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)


# ========== GESTIÓN DE PUBLICACIONES ==========

def create_post_view(request):
    """Vista para el formulario de crear publicaciones"""
    return render(request, 'create_post.html')


@csrf_exempt
def publish_content(request):
    """API para publicar contenido en Instagram"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método no permitido'}, status=405)
    
    try:
        data = json.loads(request.body)
        content_type = data.get('content_type')  # 'post', 'carousel', 'reel', 'story'
        
        from automation.services import (
            simple_instagram_post,
            create_instagram_carousel,
            create_instagram_reel,
            create_instagram_story
        )
        
        if content_type == 'post':
            image_url = data.get('image_url')
            caption = data.get('caption', '')
            
            if not image_url:
                return JsonResponse({'success': False, 'error': 'image_url es requerido'}, status=400)
            
            result = simple_instagram_post(image_url, caption)
            
        elif content_type == 'carousel':
            media_urls = data.get('media_urls', [])
            caption = data.get('caption', '')
            
            if not media_urls or len(media_urls) < 2:
                return JsonResponse({'success': False, 'error': 'Se requieren al menos 2 URLs de media'}, status=400)
            
            result = create_instagram_carousel(media_urls, caption)
            
        elif content_type == 'reel':
            video_url = data.get('video_url')
            caption = data.get('caption', '')
            cover_url = data.get('cover_url')
            
            if not video_url:
                return JsonResponse({'success': False, 'error': 'video_url es requerido'}, status=400)
            
            result = create_instagram_reel(video_url, caption, cover_url)
            
        elif content_type == 'story':
            media_url = data.get('media_url')
            media_type = data.get('media_type', 'image')
            
            if not media_url:
                return JsonResponse({'success': False, 'error': 'media_url es requerido'}, status=400)
            
            result = create_instagram_story(media_url, media_type)
            
        else:
            return JsonResponse({'success': False, 'error': 'Tipo de contenido no válido'}, status=400)
        
        if 'error' in result:
            return JsonResponse({'success': False, 'error': result['error']}, status=400)
        
        return JsonResponse(result)
        
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'JSON inválido'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
