import os
from pathlib import Path
import time
try:
    import google.generativeai as genai
except ImportError:
    genai = None
from dotenv import load_dotenv

# Ruta del archivo .env en la raíz del proyecto
ENV_PATH = Path(__file__).resolve().parents[1] / '.env'
_model = None
_api_key = None
_last_init = 0


def _load_env_once():
    """Carga el archivo .env desde la raíz del proyecto si existe."""
    if ENV_PATH.exists():
        load_dotenv(ENV_PATH)


def _ensure_client():
    """Inicializa o actualiza el cliente de Gemini si la API key cambió."""
    global _model, _api_key, _last_init
    _load_env_once()
    key = os.getenv('GEMINI_API_KEY')

    # Si no hay clave, desactiva el cliente
    if key is None:
        if _model is not None:
            _model = None
            _api_key = None
        return None

    # Si no hay modelo o la clave cambió, vuelve a configurar Gemini
    if _model is None or _api_key != key:
        if genai is None:
            _model = None
            _api_key = None
            return None
        try:
            genai.configure(api_key=key)
            _model = genai.GenerativeModel('gemini-2.5-flash')
            _api_key = key
            _last_init = time.time()
        except Exception:
            _model = None
            _api_key = None
    return _model


def generate_reply(user_message, user_context=None):
    """Genera una respuesta usando Gemini o un mensaje por defecto si no hay conexión."""
    model = _ensure_client()
    if model is None:
        return "¡Hola! Gracias por tu mensaje. En este momento no puedo generar una respuesta automática, pero te responderé pronto 😊"
    try:
        # Cargar configuración del negocio desde el .env
        _load_env_once()
        company_name = os.getenv('COMPANY_NAME', 'Loomy')
        company_mission = os.getenv('COMPANY_MISSION', '')
        target_audience = os.getenv('TARGET_AUDIENCE', '')
        products_services = os.getenv('PRODUCTS_SERVICES', '')
        response_tone = os.getenv('RESPONSE_TONE', 'amigable y conciso')
        special_instructions = os.getenv('SPECIAL_INSTRUCTIONS', '')

        # Construir el prompt personalizado para Gemini
        prompt = f"""Eres {company_name}, un asistente virtual para Instagram.

Información de la empresa:
- Misión: {company_mission if company_mission else 'Ayudar a los clientes'}
- Público objetivo: {target_audience if target_audience else 'Clientes en general'}
- Productos/Servicios: {products_services if products_services else 'Diversos productos'}

Tono de respuesta: {response_tone}

Instrucciones especiales: {special_instructions if special_instructions else 'Responder siempre de manera amigable y profesional'}

Responde de forma cordial, útil y concisa. Usa emojis ocasionalmente. Mantén las respuestas cortas (máximo 2-3 líneas) ya que es Instagram.

Mensaje del usuario: {user_message}

Tu respuesta:"""

        # Generar contenido con Gemini
        response = model.generate_content(prompt)
        reply = response.text.strip()
        return reply
    except Exception:
        return "¡Hola! Gracias por tu mensaje. En este momento estoy experimentando algunos problemas técnicos, pero te responderé pronto 😊"


def generate_contextual_reply(user_message, conversation_history=None):
    """Genera una respuesta considerando el historial de conversación."""
    model = _ensure_client()
    if model is None:
        return generate_reply(user_message)
    try:
        # Cargar configuración del negocio
        _load_env_once()
        company_name = os.getenv('COMPANY_NAME', 'Loomy')

        # Crear prompt con contexto de la conversación
        prompt = f"Eres {company_name}, un asistente virtual para Instagram. Respondes de manera amigable y concisa.\n\n"
        if conversation_history:
            prompt += "Historial de conversación:\n"
            for msg in conversation_history[-5:]:
                role = "Usuario" if msg.get("is_user") else "Tú"
                prompt += f"{role}: {msg.get('text', '')}\n"
            prompt += "\n"
        prompt += f"Usuario: {user_message}\n\nTu respuesta (máximo 2-3 líneas):"
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception:
        return generate_reply(user_message)
