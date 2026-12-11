from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from django.shortcuts import redirect


def home(request):
    return redirect('login')  # 'login' es el name de tu ruta en F37/presentation/urls.py

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('api/', include('F37.presentation.urls')),
]