import os
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

# Cargar .env desde la raíz del proyecto
ENV_PATH = Path(__file__).resolve().parents[1] / '.env'
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

# Usar los tokens del archivo .env
ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
IG_BUSINESS_ID = os.getenv("IG_ACCOUNT_ID")
GRAPH_URL = "https://graph.facebook.com/v21.0"

class InstagramService:
    """Servicio principal para Instagram Graph API"""
    
    def __init__(self):
        self.access_token = ACCESS_TOKEN
        self.account_id = IG_BUSINESS_ID
        self.base_url = GRAPH_URL
    
    def make_request(self, url, method='GET', data=None):
        """Realizar petición HTTP a Instagram API"""
        try:
            if method == 'GET':
                response = requests.get(url)
            elif method == 'POST':
                response = requests.post(url, json=data)
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Error en petición a Instagram API: {e}")
            return None
    
    def get_user_info(self):
        """Obtener información del perfil"""
        url = f"{GRAPH_URL}/{self.account_id}?fields=id,username,account_type,media_count&access_token={self.access_token}"
        return self.make_request(url)
    
    def get_media_list(self, limit=25):
        """Obtener lista de posts"""
        url = f"{GRAPH_URL}/{self.account_id}/media?fields=id,caption,media_type,media_url,permalink,timestamp&limit={limit}&access_token={self.access_token}"
        return self.make_request(url)
    
    def get_conversations(self):
        """Obtener conversaciones de DM"""
        url = f"{GRAPH_URL}/{self.account_id}/conversations?access_token={self.access_token}"
        return self.make_request(url)

def publish_post(caption, image_url):
    """Publicar un post en Instagram"""
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
    payload = {
        "caption": caption,
        "image_url": image_url,
        "access_token": ACCESS_TOKEN
    }
    response = requests.post(url, data=payload)
    return response.json()

def auto_reply_dm(user_id, message):
    """Responder automáticamente a mensajes directos de Instagram"""
    print(f"🚨 AUTO_REPLY_DM LLAMADO:")
    print(f"   User ID: {user_id}")
    print(f"   Mensaje: {message}")
    print(f"   🔍 Para Instagram necesitamos conversation_id, no user_id")
    
    # Instagram requiere el conversation_id, no el user_id
    # Por ahora, solo logueamos la respuesta
    print(f"📤 Respuesta automática preparada: {message}")
    
    # TODO: Implementar respuesta real cuando tengamos conversation_id
    return {"status": "logged", "message": "Respuesta registrada en logs", "user_id": user_id}

def send_instagram_message(recipient_igsid, message_text):
    """
    Enviar mensaje directo de Instagram usando el formato correcto de la API.
    Para Instagram Messaging, usamos el endpoint /me/messages con recipient_id
    
    Args:
        recipient_igsid: Instagram-scoped ID (IGSID) del destinatario (sender_id del webhook)
        message_text: Texto del mensaje (máximo 1000 caracteres)
    
    Returns:
        dict: Respuesta de la API con recipient_id y message_id
    """
    print(f"🚨 SEND_INSTAGRAM_MESSAGE LLAMADO:")
    print(f"   Recipient IGSID: {recipient_igsid}")
    print(f"   Mensaje: {message_text}")
    
    if not ACCESS_TOKEN:
        print(f"❌ ERROR: PAGE_ACCESS_TOKEN no está configurado en .env")
        return {"error": "Token no configurado"}
    
    print(f"   Token: {ACCESS_TOKEN[:20]}...")
    
    # Endpoint correcto para Instagram Messaging API
    # Usamos el IG_BUSINESS_ID (Page ID) en lugar de 'me'
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/messages"
    
    payload = {
        "recipient": {
            "id": recipient_igsid
        },
        "message": {
            "text": message_text[:1000]
        },
        "messaging_type": "RESPONSE",  # Respuesta dentro de 24h
        "tag": "HUMAN_AGENT"  # Tag para respuesta de agente humano
    }
    
    params = {
        "access_token": ACCESS_TOKEN
    }
    
    print(f"📡 URL de envío: {url}")
    print(f"📦 Payload: {json.dumps(payload, indent=2)}")
    
    try:
        # Enviar el mensaje
        response = requests.post(url, json=payload, params=params)
        print(f"📤 Status Code: {response.status_code}")
        print(f"📤 Respuesta: {response.text}")
        
        if response.status_code == 200:
            print("✅ Mensaje enviado exitosamente")
            return response.json()
        else:
            print(f"❌ Error enviando mensaje: Status {response.status_code}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción enviando mensaje: {e}")
        return {"error": str(e)}

def react_to_comment(comment_id, message="¡Gracias por tu comentario!"):
    """Responder a comentarios de Instagram"""
    print(f"🚨 RESPONDIENDO A COMENTARIO:")
    print(f"   Comment ID: {comment_id}")
    print(f"   Mensaje: {message}")
    
    url = f"{GRAPH_URL}/{comment_id}/replies"
    payload = {
        "message": message,
        "access_token": ACCESS_TOKEN
    }
    
    print(f"📡 URL de respuesta: {url}")
    print(f"📦 Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, data=payload)
        print(f"📤 Status Code: {response.status_code}")
        print(f"📤 Respuesta: {response.text}")
        
        if response.status_code == 200:
            print("✅ Respuesta a comentario enviada exitosamente")
            return response.json()
        else:
            print(f"❌ Error respondiendo comentario: Status {response.status_code}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción respondiendo comentario: {e}")
        return {"error": str(e)}

# Alias para mantener compatibilidad
def reply_to_comment(comment_id, message):
    """Alias para react_to_comment"""
    return react_to_comment(comment_id, message)

def get_instagram_insights():
    """Obtener métricas de Instagram"""
    service = InstagramService()
    insights_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/insights?metric=impressions,reach,profile_views&period=day&access_token={ACCESS_TOKEN}"
    return service.make_request(insights_url)

# ========== PÁGINAS: ENGAGEMENT Y METADATA ==========

def get_page_engagement():
    """
    Obtener engagement de la página (pages_read_engagement)
    Incluye: comentarios, reacciones, shares, etc.
    """
    print(f"📊 Obteniendo engagement de la página...")
    
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}"
    params = {
        "fields": "engagement,follower_count,follows_count,media_count,profile_picture_url",
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Engagement obtenido: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error obteniendo engagement: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo engagement: {e}")
        return {"error": str(e)}

def get_post_comments(media_id):
    """
    Obtener comentarios de un post específico (pages_read_engagement)
    
    Args:
        media_id: ID del post/reel/historia
    
    Returns:
        dict: Lista de comentarios con username, text, timestamp, id
    """
    print(f"💬 Obteniendo comentarios del post {media_id}...")
    
    url = f"{GRAPH_URL}/{media_id}/comments"
    params = {
        "fields": "id,text,username,timestamp,like_count,replies",
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Comentarios obtenidos: {len(data.get('data', []))} comentarios")
            return data
        else:
            print(f"❌ Error obteniendo comentarios: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo comentarios: {e}")
        return {"error": str(e)}

def get_story_mentions(story_id):
    """
    Obtener menciones en una historia específica (pages_read_engagement)
    
    Args:
        story_id: ID de la historia
    
    Returns:
        dict: Lista de menciones
    """
    print(f"📢 Obteniendo menciones de la historia {story_id}...")
    
    url = f"{GRAPH_URL}/{story_id}/mentions"
    params = {
        "fields": "id,username,timestamp,media_id",
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Menciones obtenidas: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error obteniendo menciones: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo menciones: {e}")
        return {"error": str(e)}

def get_media_insights(media_id):
    """
    Obtener insights de un post/reel específico (instagram_manage_insights)
    
    Args:
        media_id: ID del contenido
    
    Returns:
        dict: Métricas como impressions, reach, engagement, saves, shares
    """
    print(f"📈 Obteniendo insights del media {media_id}...")
    
    # Métricas disponibles según tipo de contenido
    # Posts: impressions, reach, saved, video_views
    # Reels: plays, reach, likes, comments, shares, saved
    # Stories: impressions, reach, replies, exits
    
    url = f"{GRAPH_URL}/{media_id}/insights"
    params = {
        "metric": "impressions,reach,engagement,saved,video_views,likes,comments,shares",
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Insights obtenidos: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error obteniendo insights: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo insights: {e}")
        return {"error": str(e)}

def get_account_insights(period='day', metrics=None):
    """
    Obtener insights de la cuenta completa (instagram_manage_insights)
    
    Args:
        period: 'day', 'week', 'days_28', 'lifetime'
        metrics: Lista de métricas a obtener
    
    Returns:
        dict: Métricas de la cuenta
    """
    if metrics is None:
        metrics = [
            'impressions',
            'reach',
            'follower_count',
            'email_contacts',
            'phone_call_clicks',
            'text_message_clicks',
            'get_directions_clicks',
            'website_clicks',
            'profile_views'
        ]
    
    print(f"📊 Obteniendo insights de la cuenta (período: {period})...")
    
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/insights"
    params = {
        "metric": ','.join(metrics),
        "period": period,
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Insights de cuenta obtenidos: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error obteniendo insights de cuenta: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo insights de cuenta: {e}")
        return {"error": str(e)}

def update_page_metadata(field, value):
    """
    Actualizar metadata de la página (pages_manage_metadata)
    
    Args:
        field: Campo a actualizar (about, bio, website, etc.)
        value: Nuevo valor
    
    Returns:
        dict: Resultado de la actualización
    """
    print(f"✏️ Actualizando metadata de página: {field} = {value}")
    
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}"
    payload = {
        field: value,
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.post(url, data=payload)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Metadata actualizada: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error actualizando metadata: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción actualizando metadata: {e}")
        return {"error": str(e)}

def get_page_metadata():
    """
    Obtener metadata actual de la página (pages_manage_metadata)
    
    Returns:
        dict: Información de la página (username, name, biography, website, etc.)
    """
    print(f"📋 Obteniendo metadata de la página...")
    
    url = f"{GRAPH_URL}/{IG_BUSINESS_ID}"
    params = {
        "fields": "id,username,name,biography,website,profile_picture_url,followers_count,follows_count,media_count",
        "access_token": ACCESS_TOKEN
    }
    
    try:
        response = requests.get(url, params=params)
        print(f"📤 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Metadata obtenida: {json.dumps(data, indent=2)}")
            return data
        else:
            print(f"❌ Error obteniendo metadata: {response.text}")
            return {"error": f"Status {response.status_code}", "response": response.text}
            
    except Exception as e:
        print(f"❌ Excepción obteniendo metadata: {e}")
        return {"error": str(e)}


# ========== GESTIÓN DE PUBLICACIONES - pages_manage_posts ==========

def simple_instagram_post(image_url, caption=""):
    """
    Publicar imagen en Instagram de forma simplificada (estilo Facebook)
    Automatiza el proceso de 2 pasos en una sola función.
    
    Args:
        image_url: URL pública de la imagen
        caption: Texto de la publicación (opcional)
    
    Returns:
        dict: {"success": True, "media_id": "123...", "permalink": "https://..."}
    
    Ejemplo de uso:
        result = simple_instagram_post(
            image_url="https://tusitio.com/imagen.jpg",
            caption="💼 ¡Estamos contratando! Envía tu CV a empleo@empresa.com"
        )
    """
    print(f"📸 PUBLICANDO EN INSTAGRAM (Modo Simple)")
    print(f"   🖼️ Imagen: {image_url}")
    print(f"   📝 Caption: {caption[:50] if caption else '(sin caption)'}...")
    
    try:
        # PASO 1: Crear container de media
        print(f"[1/2] Creando container de media...")
        container_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
        container_payload = {
            "image_url": image_url,
            "caption": caption[:2200] if caption else "",
            "access_token": ACCESS_TOKEN
        }
        
        container_response = requests.post(container_url, data=container_payload)
        
        if container_response.status_code != 200:
            error_msg = container_response.json().get('error', {}).get('message', container_response.text)
            print(f"❌ Error en container: {error_msg}")
            return {
                "success": False,
                "error": f"Container creation failed: {error_msg}",
                "step": 1
            }
        
        creation_id = container_response.json().get('id')
        print(f"✅ Container creado: {creation_id}")
        
        # PASO 2: Publicar el container
        print(f"[2/2] Publicando post...")
        publish_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media_publish"
        publish_payload = {
            "creation_id": creation_id,
            "access_token": ACCESS_TOKEN
        }
        
        publish_response = requests.post(publish_url, data=publish_payload)
        
        if publish_response.status_code != 200:
            error_msg = publish_response.json().get('error', {}).get('message', publish_response.text)
            print(f"❌ Error publicando: {error_msg}")
            return {
                "success": False,
                "error": f"Publishing failed: {error_msg}",
                "step": 2,
                "creation_id": creation_id
            }
        
        media_id = publish_response.json().get('id')
        
        # Obtener permalink (URL pública del post)
        print(f"[3/3] Obteniendo URL pública...")
        media_url = f"{GRAPH_URL}/{media_id}"
        media_params = {
            "fields": "id,permalink",
            "access_token": ACCESS_TOKEN
        }
        media_response = requests.get(media_url, params=media_params)
        permalink = media_response.json().get('permalink', '') if media_response.status_code == 200 else ''
        
        print(f"✅ ¡POST PUBLICADO EXITOSAMENTE!")
        print(f"   📍 Media ID: {media_id}")
        print(f"   🔗 URL: {permalink}")
        
        return {
            "success": True,
            "media_id": media_id,
            "permalink": permalink,
            "message": "Post publicado exitosamente en Instagram"
        }
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        return {
            "success": False,
            "error": f"Request error: {str(e)}"
        }
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}"
        }


def create_instagram_post(image_url, caption, location_id=None, product_tags=None):
    """
    Crear una publicación de imagen en Instagram (pages_manage_posts)
    
    Args:
        image_url: URL de la imagen (debe ser accesible públicamente)
        caption: Texto de la publicación (máximo 2200 caracteres)
        location_id: ID de ubicación (opcional)
        product_tags: Lista de productos a etiquetar (opcional)
    
    Returns:
        dict: Respuesta con creation_id
        
    Proceso de 2 pasos:
    1. Crear container de media
    2. Publicar el container
    """
    print(f"📸 Creando post de Instagram...")
    print(f"   🖼️ Imagen: {image_url}")
    print(f"   📝 Caption: {caption[:50]}...")
    
    try:
        # Paso 1: Crear container de media
        container_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
        container_payload = {
            "image_url": image_url,
            "caption": caption[:2200],
            "access_token": ACCESS_TOKEN
        }
        
        if location_id:
            container_payload["location_id"] = location_id
        
        if product_tags:
            container_payload["product_tags"] = product_tags
        
        print(f"📡 Creando container de media...")
        container_response = requests.post(container_url, data=container_payload)
        
        if container_response.status_code != 200:
            print(f"❌ Error creando container: {container_response.text}")
            return {"error": f"Status {container_response.status_code}", "response": container_response.text}
        
        container_data = container_response.json()
        creation_id = container_data.get('id')
        
        print(f"✅ Container creado: {creation_id}")
        
        # Paso 2: Publicar el container
        publish_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media_publish"
        publish_payload = {
            "creation_id": creation_id,
            "access_token": ACCESS_TOKEN
        }
        
        print(f"📡 Publicando post...")
        publish_response = requests.post(publish_url, data=publish_payload)
        
        if publish_response.status_code != 200:
            print(f"❌ Error publicando: {publish_response.text}")
            return {"error": f"Status {publish_response.status_code}", "response": publish_response.text}
        
        publish_data = publish_response.json()
        media_id = publish_data.get('id')
        
        print(f"✅ Post publicado exitosamente: {media_id}")
        return {
            "success": True,
            "media_id": media_id,
            "message": "Post publicado exitosamente"
        }
        
    except Exception as e:
        print(f"❌ Excepción creando post: {e}")
        return {"error": str(e)}


def create_instagram_carousel(media_urls, caption, location_id=None):
    """
    Crear una publicación carrusel (múltiples imágenes/videos)
    
    Args:
        media_urls: Lista de URLs de imágenes/videos
        caption: Texto de la publicación
        location_id: ID de ubicación (opcional)
    
    Returns:
        dict: Respuesta con media_id
    """
    print(f"🎠 Creando carrusel con {len(media_urls)} elementos...")
    
    try:
        # Paso 1: Crear containers para cada media
        children_ids = []
        
        for idx, url in enumerate(media_urls):
            print(f"📸 Creando container {idx+1}/{len(media_urls)}...")
            
            container_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
            
            # Determinar si es imagen o video
            is_video = url.lower().endswith(('.mp4', '.mov'))
            
            container_payload = {
                "access_token": ACCESS_TOKEN
            }
            
            if is_video:
                container_payload["media_type"] = "VIDEO"
                container_payload["video_url"] = url
            else:
                container_payload["image_url"] = url
            
            # Solo el primer item es el contenedor principal
            container_payload["is_carousel_item"] = True
            
            response = requests.post(container_url, data=container_payload)
            
            if response.status_code != 200:
                print(f"❌ Error creando container {idx+1}: {response.text}")
                continue
            
            child_id = response.json().get('id')
            children_ids.append(child_id)
            print(f"✅ Container {idx+1} creado: {child_id}")
        
        if not children_ids:
            return {"error": "No se pudo crear ningún container"}
        
        # Paso 2: Crear el container del carrusel
        print(f"🎠 Creando container de carrusel...")
        carousel_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
        carousel_payload = {
            "media_type": "CAROUSEL",
            "caption": caption[:2200],
            "children": ",".join(children_ids),
            "access_token": ACCESS_TOKEN
        }
        
        if location_id:
            carousel_payload["location_id"] = location_id
        
        carousel_response = requests.post(carousel_url, data=carousel_payload)
        
        if carousel_response.status_code != 200:
            print(f"❌ Error creando carrusel: {carousel_response.text}")
            return {"error": carousel_response.text}
        
        carousel_id = carousel_response.json().get('id')
        print(f"✅ Carrusel creado: {carousel_id}")
        
        # Paso 3: Publicar el carrusel
        print(f"📡 Publicando carrusel...")
        publish_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media_publish"
        publish_payload = {
            "creation_id": carousel_id,
            "access_token": ACCESS_TOKEN
        }
        
        publish_response = requests.post(publish_url, data=publish_payload)
        
        if publish_response.status_code != 200:
            print(f"❌ Error publicando carrusel: {publish_response.text}")
            return {"error": publish_response.text}
        
        media_id = publish_response.json().get('id')
        print(f"✅ Carrusel publicado: {media_id}")
        
        return {
            "success": True,
            "media_id": media_id,
            "message": f"Carrusel de {len(children_ids)} elementos publicado"
        }
        
    except Exception as e:
        print(f"❌ Excepción creando carrusel: {e}")
        return {"error": str(e)}


def create_instagram_reel(video_url, caption, cover_url=None, share_to_feed=True):
    """
    Crear un Reel en Instagram
    
    Args:
        video_url: URL del video (debe ser accesible públicamente)
        caption: Texto del reel
        cover_url: URL de la imagen de portada (opcional)
        share_to_feed: Si se comparte también en el feed (default: True)
    
    Returns:
        dict: Respuesta con media_id
    """
    print(f"🎬 Creando Reel de Instagram...")
    print(f"   🎥 Video: {video_url}")
    print(f"   📝 Caption: {caption[:50]}...")
    
    try:
        # Paso 1: Crear container del reel
        container_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
        container_payload = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption[:2200],
            "share_to_feed": share_to_feed,
            "access_token": ACCESS_TOKEN
        }
        
        if cover_url:
            container_payload["cover_url"] = cover_url
        
        print(f"📡 Creando container del reel...")
        container_response = requests.post(container_url, data=container_payload)
        
        if container_response.status_code != 200:
            print(f"❌ Error creando container: {container_response.text}")
            return {"error": container_response.text}
        
        creation_id = container_response.json().get('id')
        print(f"✅ Container creado: {creation_id}")
        
        # Paso 2: Esperar a que el video se procese
        print(f"⏳ Esperando procesamiento del video...")
        import time
        time.sleep(5)  # Esperar 5 segundos para procesamiento inicial
        
        # Paso 3: Publicar el reel
        publish_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media_publish"
        publish_payload = {
            "creation_id": creation_id,
            "access_token": ACCESS_TOKEN
        }
        
        print(f"📡 Publicando reel...")
        publish_response = requests.post(publish_url, data=publish_payload)
        
        if publish_response.status_code != 200:
            print(f"❌ Error publicando reel: {publish_response.text}")
            return {"error": publish_response.text}
        
        media_id = publish_response.json().get('id')
        print(f"✅ Reel publicado exitosamente: {media_id}")
        
        return {
            "success": True,
            "media_id": media_id,
            "message": "Reel publicado exitosamente"
        }
        
    except Exception as e:
        print(f"❌ Excepción creando reel: {e}")
        return {"error": str(e)}


def create_instagram_story(media_url, media_type='image'):
    """
    Crear una historia en Instagram
    
    Args:
        media_url: URL de la imagen o video
        media_type: 'image' o 'video'
    
    Returns:
        dict: Respuesta con media_id
    """
    print(f"📱 Creando historia de Instagram...")
    print(f"   📸 Tipo: {media_type}")
    print(f"   🖼️ URL: {media_url}")
    
    try:
        # Crear y publicar historia en un solo paso
        url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media"
        
        payload = {
            "access_token": ACCESS_TOKEN
        }
        
        if media_type.lower() == 'video':
            payload["media_type"] = "STORIES"
            payload["video_url"] = media_url
        else:
            payload["media_type"] = "STORIES"
            payload["image_url"] = media_url
        
        print(f"📡 Creando container de historia...")
        container_response = requests.post(url, data=payload)
        
        if container_response.status_code != 200:
            print(f"❌ Error creando historia: {container_response.text}")
            return {"error": container_response.text}
        
        creation_id = container_response.json().get('id')
        print(f"✅ Container creado: {creation_id}")
        
        # Publicar historia
        publish_url = f"{GRAPH_URL}/{IG_BUSINESS_ID}/media_publish"
        publish_payload = {
            "creation_id": creation_id,
            "access_token": ACCESS_TOKEN
        }
        
        print(f"📡 Publicando historia...")
        publish_response = requests.post(publish_url, data=publish_payload)
        
        if publish_response.status_code != 200:
            print(f"❌ Error publicando historia: {publish_response.text}")
            return {"error": publish_response.text}
        
        media_id = publish_response.json().get('id')
        print(f"✅ Historia publicada: {media_id}")
        
        return {
            "success": True,
            "media_id": media_id,
            "message": "Historia publicada exitosamente"
        }
        
    except Exception as e:
        print(f"❌ Excepción creando historia: {e}")
        return {"error": str(e)}


def delete_instagram_media(media_id):
    """
    Eliminar una publicación de Instagram
    
    Args:
        media_id: ID del media a eliminar
    
    Returns:
        dict: Respuesta de la API
        
    Nota: Solo puedes eliminar posts propios que tengan menos de 24 horas
    """
    print(f"🗑️ Eliminando media de Instagram: {media_id}")
    
    try:
        url = f"{GRAPH_URL}/{media_id}"
        params = {
            "access_token": ACCESS_TOKEN
        }
        
        response = requests.delete(url, params=params)
        
        if response.status_code == 200:
            print(f"✅ Media eliminado exitosamente")
            return {
                "success": True,
                "message": "Media eliminado exitosamente"
            }
        else:
            print(f"❌ Error eliminando media: {response.text}")
            return {"error": response.text}
            
    except Exception as e:
        print(f"❌ Excepción eliminando media: {e}")
        return {"error": str(e)}


def update_instagram_caption(media_id, new_caption):
    """
    Actualizar el caption de una publicación
    
    Args:
        media_id: ID del media
        new_caption: Nuevo texto del caption
    
    Returns:
        dict: Respuesta de la API
        
    Nota: Solo disponible para algunos tipos de posts
    """
    print(f"✏️ Actualizando caption del media: {media_id}")
    print(f"   📝 Nuevo caption: {new_caption[:50]}...")
    
    try:
        url = f"{GRAPH_URL}/{media_id}"
        payload = {
            "caption": new_caption[:2200],
            "access_token": ACCESS_TOKEN
        }
        
        response = requests.post(url, data=payload)
        
        if response.status_code == 200:
            print(f"✅ Caption actualizado exitosamente")
            return {
                "success": True,
                "message": "Caption actualizado exitosamente"
            }
        else:
            print(f"❌ Error actualizando caption: {response.text}")
            return {"error": response.text}
            
    except Exception as e:
        print(f"❌ Excepción actualizando caption: {e}")
        return {"error": str(e)}
