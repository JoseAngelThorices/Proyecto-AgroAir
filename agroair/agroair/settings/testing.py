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

DEBUG = False

# Disable password validator
AUTH_PASSWORD_VALIDATORS = []

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse'
        }
    },
    'formatters': {
        'verbose': {
            'format': '%(levelname)s %(asctime)s %(module)s %(message)s'
        },
    },
    'handlers': {
        # Send all messages to console
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
        },
        'file': {
            'level':
            'WARNING',
            'class':
            'logging.handlers.TimedRotatingFileHandler',
            'filename':
            '{}/agroair.log'.format(
                BASE_PATH.ancestor(1).child('logs')),  # noqa: F405
            'when':
            'W0',
            'backupCount':
            5,
            'formatter':
            'verbose'
        },
    },
    'loggers': {
        # This is the "catch all" logger
        '': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    }
}
