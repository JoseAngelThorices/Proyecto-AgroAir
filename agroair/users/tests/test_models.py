import os
from uuid import UUID

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from users.models import jwt_get_secret_key, validate_square

from agroair.settings.base import BASE_PATH

user = {
    'username': 'user',
    'password': 'pass',
    'email': 'user@test.com',
    'is_active': True
}


class TestUserModel(TestCase):

    def test_user_model_image_ko(self):
        path = os.path.join(BASE_PATH, 'users/tests/images/avatar_ko.png')

        image = SimpleUploadedFile(name='test_image.jpg',
                                   content=open(path, 'rb').read(),
                                   content_type='image/png')
        with self.assertRaises(ValidationError):
            validate_square(image)

    def test_jwt_get_secret_key(self):
        db_user = get_user_model().objects.create_user(**user)

        secret = jwt_get_secret_key(db_user)
        assert isinstance(secret, UUID)
