import uuid

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.files.images import get_image_dimensions
from django.db import models
from django.utils.translation import ugettext_lazy as _


def validate_square(image):
    w, h = get_image_dimensions(image)

    if w != h:
        raise ValidationError(_('Must be a square image'))


class UserProfile(AbstractUser):
    jwt_secret = models.UUIDField(default=uuid.uuid4)
    image = models.ImageField(upload_to='users',
                              validators=[validate_square],
                              blank=True)
    phone = models.IntegerField(help_text=_('phone'), default=0)


def jwt_get_secret_key(obj):
    return obj.jwt_secret
