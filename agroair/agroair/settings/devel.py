from .base import *  # noqa: F403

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

DEBUG = True

# Disable password validator
AUTH_PASSWORD_VALIDATORS = []
