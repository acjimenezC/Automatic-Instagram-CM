# 🤖 Automatic Instagram CM (Community Manager)

Bot automatizado de Instagram con inteligencia artificial para gestión completa de presencia en redes sociales: respuestas automáticas, publicaciones programadas y análisis de métricas en tiempo real.

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.0-green.svg)](https://www.djangoproject.com/)
[![Instagram API](https://img.shields.io/badge/Instagram%20API-v21.0-E4405F.svg)](https://developers.facebook.com/docs/instagram-api)
[![Gemini AI](https://img.shields.io/badge/Gemini-2.5%20Flash-orange.svg)](https://ai.google.dev/)

---

## 📋 Índice

- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Tecnologías](#️-tecnologías)
- [Instalación](#-instalación)
- [Configuración](#️-configuración)
- [Uso](#-uso)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Diagramas](#-diagramas)
- [API Endpoints](#-api-endpoints)
- [Licencia](#-licencia)

---

## 🚀 Características

### 🤖 **Bot Conversacional con IA**
- ✅ Respuestas automáticas con **Google Gemini 2.5 Flash**
- ✅ Procesamiento de mensajes directos, comentarios y menciones
- ✅ Respuestas contextuales basadas en perfil de negocio
- ✅ Panel de aprobación humana antes de enviar
- ✅ Simulador de chat para pruebas

### 📸 **Publicación Automatizada**
- ✅ Posts simples (imágenes)
- ✅ Reels (videos cortos)
- ✅ Historias (24 horas)
- ✅ Carruseles (múltiples imágenes)
- ✅ Interfaz web intuitiva
- ✅ Proceso automatizado de 2 pasos

### 📊 **Monitoreo y Analytics**
- ✅ Dashboard en tiempo real con Chart.js
- ✅ Recolección automática via webhooks
- ✅ Métricas de cuenta (seguidores, impresiones, alcance)
- ✅ Métricas por post (likes, comentarios, shares, engagement)
- ✅ Análisis de crecimiento (diario/semanal/mensual)
- ✅ Mapa de calor de interacciones (7 días × 24 horas)

### 🔄 **Webhooks en Tiempo Real**
- ✅ Recepción automática de mensajes
- ✅ Notificaciones de comentarios
- ✅ Menciones en historias
- ✅ Métricas de historias instantáneas

---

## 🏗️ Arquitectura

### **Patrón: MVC + Service Layer**

```
┌─────────────────────────────────────────┐
│         Instagram Graph API             │
│         (Meta Developers)               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Services Layer (Business Logic)    │
│  • InstagramService (API client)        │
│  • AIService (Gemini integration)       │
│  • MonitoringService (metrics)          │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Views Layer (Controllers)          │
│  • Webhooks  • Chat Panel               │
│  • Simulator • Dashboard                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Models Layer (Data)                │
│  • InstagramMessage  • AccountMetrics   │
│  • PostMetrics       • GrowthAnalysis   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         SQLite Database                 │
└─────────────────────────────────────────┘
```

---

## 🛠️ Tecnologías

| Categoría | Tecnología |
|-----------|------------|
| **Backend** | Django 5.0, Python 3.13 |
| **Base de Datos** | SQLite (dev), PostgreSQL (prod) |
| **IA** | Google Gemini 2.5 Flash |
| **API Externa** | Instagram Graph API v21.0 |
| **Frontend** | HTML5, CSS3, JavaScript (Vanilla) |
| **Gráficos** | Chart.js 4.4.0 |
| **Webhooks** | ngrok (desarrollo) |
| **HTTP Client** | requests 2.31.0 |

---

## 📦 Instalación

### **Requisitos Previos**
- Python 3.13+
- pip
- Git
- Cuenta de Instagram Business
- Cuenta de Meta Developers
- API Key de Google Gemini

### **Paso 1: Clonar el Repositorio**
```bash
git clone https://github.com/acjimenezC/Automatic-Instagram-CM.git
cd Automatic-Instagram-CM
```

### **Paso 2: Crear Entorno Virtual**
```bash
python -m venv venv
```

**Activar (Windows):**
```bash
venv\Scripts\activate
```

**Activar (Linux/Mac):**
```bash
source venv/bin/activate
```

### **Paso 3: Instalar Dependencias**
```bash
pip install -r requirements.txt
```

### **Paso 4: Configurar Variables de Entorno**

Crea un archivo `.env` en la raíz del proyecto:

```env
# Instagram API
PAGE_ACCESS_TOKEN=tu_page_access_token_aqui
IG_ACCOUNT_ID=tu_instagram_account_id_aqui
VERIFY_TOKEN=loomy_token_2025

# Google Gemini AI
GEMINI_API_KEY=tu_gemini_api_key_aqui

# Configuración del Negocio
COMPANY_NAME=Tu Empresa
COMPANY_MISSION=Descripción de tu empresa
TARGET_AUDIENCE=Tu audiencia objetivo
PRODUCTS_SERVICES=Tus productos/servicios
RESPONSE_TONE=amigable, profesional
SPECIAL_INSTRUCTIONS=Instrucciones especiales para el bot
```

### **Paso 5: Aplicar Migraciones**
```bash
python manage.py makemigrations
python manage.py migrate
```

### **Paso 6: Iniciar el Servidor**
```bash
python manage.py runserver 8000
```

---

## ⚙️ Configuración

### **1. Obtener Tokens de Instagram**

#### **a) Crear App en Meta Developers**
1. Ve a: https://developers.facebook.com/apps/
2. Click en **"Crear app"**
3. Tipo: **"Empresa"**
4. Agrega producto: **"Instagram"**

#### **b) Configurar Permisos**
Solicita estos permisos en la App Review:
- `pages_messaging` - Enviar/recibir mensajes
- `instagram_manage_messages` - Gestionar mensajes
- `instagram_manage_comments` - Gestionar comentarios
- `pages_read_engagement` - Leer comentarios y menciones
- `instagram_manage_insights` - Acceder a métricas
- `pages_manage_posts` - Publicar contenido
- `pages_manage_metadata` - Editar perfil

#### **c) Generar Access Token**
1. Ve a: https://developers.facebook.com/tools/explorer/
2. Selecciona tu app
3. Genera token de página
4. **Extiende el token a 60 días:** https://developers.facebook.com/tools/debug/accesstoken/

#### **d) Obtener Instagram Account ID**
```bash
curl "https://graph.facebook.com/v21.0/me/accounts?access_token=TU_TOKEN"
```

### **2. Obtener API Key de Gemini**

1. Ve a: https://ai.google.dev/
2. Click en **"Get API Key"**
3. Crea un proyecto en Google Cloud
4. Activa la API de Gemini
5. Copia tu API Key

### **3. Configurar Webhooks (ngrok)**

#### **a) Instalar ngrok**
Descarga desde: https://ngrok.com/download

#### **b) Iniciar ngrok**
```bash
ngrok http 8000
```

Copia la URL generada (ej: `https://abc123.ngrok-free.app`)

#### **c) Configurar en Meta Developers**
1. Ve a: https://developers.facebook.com/apps/TU_APP_ID/webhooks/
2. Sección **"Instagram"**
3. **Callback URL:** `https://abc123.ngrok-free.app/automation/webhook/events/`
4. **Verify Token:** `loomy_token_2025` (el que pusiste en `.env`)
5. Marca los campos:
   - `messages`
   - `comments`
   - `mentions`
   - `story_insights`

---

## 🎮 Uso

### **Acceder a las Interfaces**

| Interfaz | URL | Descripción |
|----------|-----|-------------|
| **Panel de Chat** | `http://localhost:8000/automation/chat/` | Aprobar/rechazar mensajes |
| **Simulador** | `http://localhost:8000/automation/simulator/` | Probar conversaciones con IA |
| **Dashboard** | `http://localhost:8000/monitoring/` | Métricas y analytics |
| **Crear Post** | `http://localhost:8000/automation/create-post/` | Publicar contenido |

### **Comandos Útiles**

#### **Recolectar Métricas Manualmente**
```bash
python manage.py collect_metrics
```

#### **Recolectar Solo Cuenta**
```bash
python manage.py collect_metrics --account-only
```

#### **Recolectar Solo Posts**
```bash
python manage.py collect_metrics --posts-only
```

#### **Shell de Django**
```bash
python manage.py shell
```

```python
from automation.services import simple_instagram_post

# Publicar un post
result = simple_instagram_post(
    image_url="https://ejemplo.com/imagen.jpg",
    caption="¡Nueva publicación! 🚀"
)
print(result)
```

---

## 📁 Estructura del Proyecto

```
Automatic-Instagram-CM/
├── manage.py                    # CLI de Django
├── requirements.txt             # Dependencias
├── .env                         # Variables de entorno (no versionado)
├── .gitignore                   # Archivos ignorados por Git
├── db.sqlite3                   # Base de datos (no versionado)
│
├── automation/                  # App principal del bot
│   ├── __init__.py
│   ├── admin.py                # Admin de Django
│   ├── apps.py                 # Configuración de app
│   ├── models.py               # Modelo InstagramMessage
│   ├── views.py                # Webhooks, chat panel, simulador
│   ├── services.py             # Lógica Instagram API (850+ líneas)
│   ├── ai_service.py           # Integración con Gemini
│   ├── urls.py                 # Rutas de automation
│   └── migrations/             # Migraciones de BD
│
├── monitoring/                  # App de métricas
│   ├── __init__.py
│   ├── admin.py                # Admin de métricas
│   ├── models.py               # AccountMetrics, PostMetrics, etc.
│   ├── views.py                # Dashboard de analytics
│   ├── services.py             # Recolección de métricas
│   ├── urls.py                 # Rutas de monitoring
│   ├── migrations/             # Migraciones de métricas
│   └── management/
│       └── commands/
│           └── collect_metrics.py  # Comando Django
│
├── instagram_bot/              # Configuración Django
│   ├── __init__.py
│   ├── settings.py             # Configuración principal
│   ├── urls.py                 # Rutas principales
│   ├── wsgi.py                 # WSGI para producción
│   └── asgi.py                 # ASGI para async
│
├── templates/                   # Plantillas HTML
│   ├── base.html               # Template base
│   ├── ngrok_info.html         # Info de webhooks
│   ├── chat_panel.html         # Panel de aprobación
│   ├── chat_simulator.html     # Simulador de chat
│   ├── create_post.html        # Formulario de posts
│   └── monitoring/
│       └── dashboard.html      # Dashboard de métricas
│
└── static/                      # Archivos estáticos
    └── css/
        ├── style.css           # Estilos globales
        ├── chat_panel.css      # Estilos del panel
        ├── chat_simulator.css  # Estilos del simulador
        └── dashboard.css       # Estilos del dashboard
```

---

## 📊 Diagramas

### **Diagrama de Componentes**

Ver archivo: `docs/diagrams/componentes.puml`

### **Diagrama de Despliegue**

Ver archivo: `docs/diagrams/despliegue.puml`

---

## 🔌 API Endpoints

### **Automation**

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET/POST` | `/automation/webhook/events/` | Recibir webhooks de Instagram |
| `GET` | `/automation/chat/` | Panel de aprobación de mensajes |
| `POST` | `/automation/chat/approve/<id>/` | Aprobar y enviar mensaje |
| `POST` | `/automation/chat/reject/<id>/` | Rechazar mensaje |
| `GET` | `/automation/simulator/` | Simulador de chat con IA |
| `POST` | `/automation/simulator/send/` | Enviar mensaje al simulador |
| `GET` | `/automation/create-post/` | Formulario de publicación |
| `POST` | `/automation/publish/` | Publicar contenido |

### **Monitoring**

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/monitoring/` | Dashboard de métricas |
| `POST` | `/monitoring/collect-metrics/` | Recolectar métricas manualmente |
| `GET` | `/monitoring/api/metrics/` | API JSON de métricas |

---

## 🔐 Seguridad

- ✅ Tokens almacenados en `.env` (no versionado)
- ✅ Verificación de webhooks con `VERIFY_TOKEN`
- ✅ CSRF protection en formularios web
- ✅ `@csrf_exempt` solo en webhooks necesarios
- ✅ Validación de payloads de Instagram

---

## 📈 Roadmap

- [ ] Programación de publicaciones
- [ ] Respuestas automáticas sin aprobación (modo autónomo)
- [ ] Integración con Celery para tareas asíncronas
- [ ] Migración a PostgreSQL
- [ ] Deploy en AWS/Heroku
- [ ] API REST completa
- [ ] Tests unitarios y de integración
- [ ] Docker containerization

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 👨‍💻 Autor

**Tu Nombre**  
- GitHub: [@acjimenezC](https://github.com/acjimenezC)
- LinkedIn: [Tu LinkedIn](https://linkedin.com/in/tu-perfil)

---

## 🙏 Agradecimientos

- Instagram Graph API Documentation
- Google Gemini AI
- Django Framework
- Chart.js Library

---

## 📞 Soporte

Si encuentras algún problema o tienes preguntas:

1. Revisa los [Issues](https://github.com/acjimenezC/Automatic-Instagram-CM/issues) existentes
2. Crea un [Nuevo Issue](https://github.com/acjimenezC/Automatic-Instagram-CM/issues/new)
3. Consulta la [Documentación de Instagram API](https://developers.facebook.com/docs/instagram-api)

---

⭐ **Si este proyecto te fue útil, considera darle una estrella en GitHub!**
