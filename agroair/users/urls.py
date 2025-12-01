from django.urls import path
from djoser import views as djoser_views
from rest_framework_jwt import views as jwt_views
from users import views

app_name = 'users'

urlpatterns = [
    path('me/', views.AuthUserView.as_view(), name='me'),
    path('view/', views.AuthUserView.as_view(), name='user-view'),  # ✅ Usar UserSerializer con is_staff
    # path('delete/', djoser_views.UserDeleteView.as_view(), name='user-delete'),
    # path('create/', djoser_views.UserCreateView.as_view(), name='user-create'),
    path('login/', jwt_views.ObtainJSONWebToken.as_view(), name='user-login'),
    path('login/refresh/',
         jwt_views.RefreshJSONWebToken.as_view(),
         name='user-login-refresh'),
    path('login/verify/',
         jwt_views.VerifyJSONWebToken.as_view(),
         name='user-login-verify'),
]
