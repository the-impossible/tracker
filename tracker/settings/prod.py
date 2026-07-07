from .base import *

# # Database
# # https://docs.djangoproject.com/en/5.1/ref/settings/#databases

ALLOWED_HOSTS = ['canparservices.com', 'www.canparservices.com']

# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': 'localhost',
        'PORT': 3306,
    }
}


STATIC_ROOT = '/home/canplfuw/public_html/static'
MEDIA_ROOT = '/home/canplfuw/public_html/media'


HTTP = 'https://'
