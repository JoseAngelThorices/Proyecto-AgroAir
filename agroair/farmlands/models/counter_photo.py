from datetime import datetime
from .zone import Zone
from django.db import models

def counter_upload_path(instance, filename):
    date = datetime.now().strftime('%Y-%m-%d')
    extension = filename.split('.')[-1]
    return f'counter/{instance.zone.code}-{date}.{extension}'

class CounterPhoto(models.Model):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='counter_photos')
    photo = models.ImageField(upload_to=counter_upload_path, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "L. Fotos de contador"
