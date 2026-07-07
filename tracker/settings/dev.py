from .base import *
from decouple import config

ALLOWED_HOSTS = ['*']


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': "tracker_db",
        'USER': "root",
        'PASSWORD': "@Rich@rich1",
        'HOST': 'localhost',
        'PORT': 3306,
    }
}

# Media files
MEDIA_ROOT = os.path.join(BASE_DIR, 'static')
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

HTTP = 'http://'