from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def redirect_to_automation(request):
    return redirect('automation/')

urlpatterns = [
    path('', redirect_to_automation),
    path('admin/', admin.site.urls),
    path('automation/', include('automation.urls')),
    path('monitoring/', include('monitoring.urls')),
    
    # Atajos directos para chat
    path('chat/', include('automation.urls')),
    path('simulator/', include('automation.urls')),
]
