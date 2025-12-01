import os

from django.db import models
from django.dispatch import receiver
from django.utils.translation import ugettext_lazy as _

from .farmland import Farmland


class Report(models.Model):
    """
    Each Farmland is an area of cultivable land where sensors are installed
    """
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    code = models.CharField(max_length=64,
                            unique=True,
                            help_text=_('DynamoDB name. i.e.: Valdeojo, etc.'))
    name = models.CharField(max_length=64,
                            blank=False,
                            help_text=_('Human readable name'))
    description = models.TextField(blank=True)
    farmland = models.ForeignKey(Farmland, on_delete=models.CASCADE)
    file = models.FileField(upload_to='report', blank=False)

    class Meta:
        verbose_name = "I. Informe"
        verbose_name_plural = "I. Informes"

    def __str__(self):
        return self.name


@receiver(models.signals.post_delete, sender=Report)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    """
    Deletes file from filesystem
    when corresponding `MediaFile` object is deleted.
    """
    if instance.file:
        if os.path.isfile(instance.file.path):
            os.remove(instance.file.path)


@receiver(models.signals.pre_save, sender=Report)
def auto_delete_file_on_change(sender, instance, **kwargs):
    """
    Deletes old file from filesystem
    when corresponding `MediaFile` object is updated
    with new file.
    """
    if not instance.pk:
        return False

    try:
        old_file = Report.objects.get(pk=instance.pk).file
    except Report.DoesNotExist:
        return False

    new_file = instance.file
    if not old_file == new_file:
        if os.path.isfile(old_file.path):
            os.remove(old_file.path)
