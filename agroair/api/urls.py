from django.urls import include, path
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from datetime import datetime
import django
import sys

@require_http_methods(["GET"])
def health_check(request):
    """
    Endpoint de verificación de salud del sistema
    """
    health_data = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'django_version': django.get_version(),
        'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        'application': 'AgroAir Backend',
        'checks': {
            'django_app': True,
        }
    }
    
    return JsonResponse(health_data, status=200)

app_name = 'api'

urlpatterns = [
    path('health/', health_check, name='health_check'),
    path('users/', include('users.urls')),
    path('farmlands/', include('farmlands.urls')),
]
