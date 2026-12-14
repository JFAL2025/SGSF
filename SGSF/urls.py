from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include

def home(request):
    return JsonResponse({"ok": True, "msg": "SGSF API"})

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/', include('F37.presentation.urls')),
]