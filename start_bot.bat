@echo off
echo ========================================
echo 🚀 Iniciando Instagram Bot con ngrok
echo ========================================

echo.
echo 📋 Pasos a seguir:
echo 1. Iniciando servidor Django...
echo 2. Iniciando ngrok en otra terminal...
echo 3. Configurar webhook en Meta Developer Console
echo.

echo ⚡ Iniciando servidor Django en puerto 8000...
start "Django Server" cmd /k "python manage.py runserver 8000"

timeout /t 3 /nobreak > nul

echo 🌐 Iniciando ngrok tunnel...
start "Ngrok Tunnel" cmd /k "ngrok http 8000"

echo.
echo ✅ ¡Listo! Ahora:
echo.
echo 1. Busca la URL de ngrok en la ventana que se abrió (algo como: https://abcd1234.ngrok-free.app)
echo 2. Tu webhook URL será: https://TU-NGROK-URL.ngrok-free.app/automation/webhook/events/
echo 3. Ve a Meta Developer Console para configurar el webhook
echo.
echo 📱 URLs importantes:
echo - Test conexión: https://TU-NGROK-URL.ngrok-free.app/automation/test-connection/
echo - Webhook: https://TU-NGROK-URL.ngrok-free.app/automation/webhook/events/
echo - Verify token: mi_token_de_verificacion_unico
echo.

pause