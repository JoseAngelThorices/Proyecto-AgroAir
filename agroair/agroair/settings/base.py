import datetime

import environ
from django.utils.translation import ugettext_lazy as _
from unipath import Path
from django.conf.locale.en import formats as en_formats
from urllib.parse import urlparse

BASE_PATH = (Path(__file__).absolute()).ancestor(3)

env = environ.Env(
    DATABASE_URL=(str, 'sqlite:///{}'.format(BASE_PATH.child('db.sqlite3'))),
    STORAGE_BACKEND=(str, ''),
    MONGO_DATABASE_URL=(str, '')
)

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
DATA_UPLOAD_MAX_NUMBER_FIELDS = None

if BASE_PATH.ancestor(1).child('conf', 'environ').exists():
    env.read_env(BASE_PATH.ancestor(1).child('conf', 'environ'))

if BASE_PATH.ancestor(1).child('local.env').exists():
    env.read_env(BASE_PATH.ancestor(1).child('local.env'))

SECRET_KEY = env('AGROAIR_SECRET_KEY')

ALLOWED_HOSTS = ['*']
INTERNAL_IPS = ['127.0.0.1']

INSTALLED_APPS = [
    'modeltranslation',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',

    # Third party apps
    'rest_framework',
    'webpack_loader',
    'corsheaders',
    'rangefilter',
    'import_export',
    'nested_inline',

    # Local apps
    'agroair',
    'api',
    'commons',
    'farmlands',
    'users'
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'farmlands.middleware.TimezoneMiddleware',
]

ROOT_URLCONF = 'agroair.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_PATH.child('templates'),
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'agroair.wsgi.application'

MONGO_DATABASE_URL = env('MONGO_DATABASE_URL')
MONGO_DATABASE_NAME = urlparse(MONGO_DATABASE_URL).path.strip('/')

DATABASES = {
    'default': env.db(),
    'mongo': {
        'ENGINE': 'djongo',
        'ENFORCE_SCHEMA': False,
        'NAME': MONGO_DATABASE_NAME,
        'CLIENT': {
            'host': MONGO_DATABASE_URL,
        }
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME':
        'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME':
        'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

AUTH_USER_MODEL = 'users.UserProfile'

en_formats.DATETIME_FORMAT = "jS M Y fA e"
LANGUAGE_CODE = 'es'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True

LOCALE_PATHS = (BASE_PATH.child('locale'), )

ugettext = lambda s: s  # noqa: E731
LANGUAGES = (('es', _('Spanish')), )
MODELTRANSLATION_DEFAULT_LANGUAGE = 'es'

STATICFILES_DIRS = [
    BASE_PATH.ancestor(1).child('dist'),
    BASE_PATH.child('static'),
]
STATIC_URL = '/static/'
STATIC_ROOT = BASE_PATH.ancestor(1).child('public')

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_PATH.ancestor(1).child('media')

# Crear directorio de logs si no existe
import os
LOGS_DIR = '/opt/agroair/logs'
if not os.path.exists(LOGS_DIR):
    try:
        os.makedirs(LOGS_DIR, exist_ok=True)
    except:
        LOGS_DIR = BASE_PATH.ancestor(1).child('logs')
        os.makedirs(LOGS_DIR, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '%(levelname)s %(asctime)s %(module)s %(message)s'
        },
        'indicators': {
            'format': '[%(asctime)s] [%(levelname)s] %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'simple': {
            'format': '%(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
        'indicator_file': {
            'level': 'INFO',
            'class': 'logging.handlers.TimedRotatingFileHandler',
            'filename': os.path.join(LOGS_DIR, 'django_indicators.log'),
            'when': 'midnight',
            'interval': 1,
            'backupCount': 4,
            'formatter': 'indicators',
            'encoding': 'utf-8',
            # suffix no soportado en Python 3.6 constructor, se establece después
        },
        'indicator_console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'notifications': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
        'farmlands.indicators': {
            'handlers': ['indicator_file', 'indicator_console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Configurar suffix para TimedRotatingFileHandler (Python 3.6 compatibility)
# El suffix debe establecerse después de la creación del handler
import logging
import logging.handlers
try:
    indicator_handler = logging.getLogger('farmlands.indicators').handlers[0]
    if isinstance(indicator_handler, logging.handlers.TimedRotatingFileHandler):
        indicator_handler.suffix = '%Y-%m-%d'
except (IndexError, AttributeError):
    pass  # Handler aún no inicializado, se configurará en runtime

SITE_ID = 1

# DRF settings
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ('rest_framework.permissions.AllowAny', ),
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_jwt.authentication.JSONWebTokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ),
}

JWT_AUTH = {
    'JWT_EXPIRATION_DELTA': datetime.timedelta(seconds=31104000),
    'JWT_GET_USER_SECRET_KEY': 'users.models.jwt_get_secret_key',
}

WEBPACK_LOADER = {
    'DEFAULT': {
        'BUNDLE_DIR_NAME': '',
        'STATS_FILE': BASE_PATH.ancestor(1).child('webpack-stats.json'),
    }
}

# CORS WHITELIST
CORS_ORIGIN_ALLOW_ALL = True

# AWS DATA
AWS_REGION = 'eu-central-1'
AWS_ACCESS_KEY = env('AWS_ACCESS_KEY')
AWS_SECRET_KEY = env('AWS_SECRET_KEY')

# DYNAMO_DB
TABLE_NODES = 'Node_Location'
TABLE_DATA = 'Test_table_payload2'

# Local TZ
LOCAL_TZ = 'Europe/Madrid'

if env('STORAGE_BACKEND') == 'google':
    DEFAULT_FILE_STORAGE = 'storages.backends.gcloud.GoogleCloudStorage'
    GS_BUCKET_NAME = 'agroair-storage'

    INSTALLED_APPS += ['storages']

DATABASE_ROUTERS = ['agroair.database_router.DatabaseRouter',]
