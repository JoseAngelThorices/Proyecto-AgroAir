from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status

user = {
    'username': 'user',
    'password': 'pass',
    'email': 'user@test.com',
    'is_active': True
}


class TestUserMe(TestCase):

    def setUp(self):
        """
        Create User
        """
        self.user = get_user_model().objects.create_user(**user)

    def test_user_me_no_auth(self):
        response = self.client.get(reverse('api:users:me'))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_me_ok(self):
        self.client.login(username=self.user.username,
                          password=user.get('password'))

        response = self.client.get(reverse('api:users:me'))
        assert response.status_code == status.HTTP_200_OK

    def test_user_me_data(self):
        self.client.login(username=self.user.username,
                          password=user.get('password'))

        response = self.client.get(reverse('api:users:me'))
        assert response.status_code == status.HTTP_200_OK

        assert response.data['username'] == user.get('username')
