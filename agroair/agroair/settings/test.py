from .base import *  # noqa: F403

DEBUG = True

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

# Disable password validator
AUTH_PASSWORD_VALIDATORS = []
