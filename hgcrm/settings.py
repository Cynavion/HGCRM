"""
Django settings for hgcrm project.

Frontend tooling (run from the project root):
    npm install                # once, installs vendor JS + tailwind cli
    npm run copy-vendor        # copy alpine/htmx into static/js/
    npm run build-css          # compile static/tailwind/input.css -> output.css
    npm run watch-css          # same, but rebuild on change during development

PostgreSQL — create the dev database this config points at:
    CREATE USER hgcrm_user WITH PASSWORD 'changeme-hgcrm-dev';
    CREATE DATABASE hgcrm_dev OWNER hgcrm_user;
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Application version (exposed to templates via context processor)
VERSION = '0.1.dev'
VERSION_DATE = 'DEVELOPMENT'

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-gi!nj6z^#+o94fz5vcb27wlan(a@chj#ru7d4%8qkmx@q21gh@'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']


# Application definition

INSTALLED_APPS = [
    # 'django.contrib.admin' intentionally omitted — the Django admin is disabled
    # (no use case + its login bypasses the mandatory TOTP 2FA gate).
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core.apps.CoreConfig',
    'masterdata.apps.MasterdataConfig',
    'django_countries',
    'widget_tweaks',
    'django_browser_reload',
    'django_cleanup.apps.CleanupConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django_browser_reload.middleware.BrowserReloadMiddleware',
]

ROOT_URLCONF = 'hgcrm.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'hgcrm.context_processors.settings_context',
                'hgcrm.context_processors.ui_presets',
                'hgcrm.context_processors.company_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'hgcrm.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'hgcrm_dev',
        'USER': 'hgcrm_user',
        'PASSWORD': 'changeme-hgcrm-dev',  # placeholder — edit to match your local Postgres
        'HOST': '127.0.0.1',
        'PORT': '5432',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'de-de'

TIME_ZONE = 'Europe/Berlin'

USE_I18N = True

USE_TZ = True

LOGIN_URL = '/login/'

# Issuer label shown in authenticator apps for TOTP 2FA
OTP_ISSUER = 'HGCRM'

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]

# Media (user uploads) — served from the local filesystem (no S3)
MEDIA_URL = 'media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
