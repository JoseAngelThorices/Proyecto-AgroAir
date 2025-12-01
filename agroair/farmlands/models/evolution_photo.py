from datetime import datetime
from .zone import Zone
from django.db import models

def evolution_upload_path(instance, filename):
    date = datetime.now().strftime('%Y-%m-%d')
    extension = filename.split('.')[-1]
    return f'evolution/{instance.zone.code}-{date}.{extension}'

class EvolutionPhoto(models.Model):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='evolution_photos')
    photo = models.ImageField(upload_to=evolution_upload_path, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "L. Fotos de evolución"
