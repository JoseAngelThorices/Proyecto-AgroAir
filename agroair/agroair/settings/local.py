import os
from fnmatch import fnmatch

if 'AGROAIR_SECRET_KEY' not in os.environ:
    os.environ[
        'AGROAIR_SECRET_KEY'] = 'AGROAIR local unsecret key'  # noqa: S105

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

class GlobList(list):

    def __contains__(self, key):
        for elt in self:
            if fnmatch(key, elt):
                return True
        return False


INTERNAL_IPS = GlobList(['127.0.0.1', '172.*.*.*', '192.*.*.*'])

DEBUG = True

# Disable password validator
AUTH_PASSWORD_VALIDATORS = []

# if DEBUG:
#     INSTALLED_APPS.append('debug_toolbar')  # noqa: F405
#     MIDDLEWARE.append('debug_toolbar.middleware.DebugToolbarMiddleware')  # noqa: F405
