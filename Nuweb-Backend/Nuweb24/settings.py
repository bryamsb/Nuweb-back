import os
from datetime import timedelta
from pathlib import Path

from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-r7hw7=_$g_=9@5^ydgxnb^1nv9u!a4n!$c4$#_)+fulpdmk(yd'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

# Aplicaciones de Django
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

# Aplicaciones personalizadas
CUSTOM_APPS = [
    "apps.core",
    "apps.activity",
    "apps.contactus",
    "apps.testimony",
    "apps.area",
    "apps.socialnetwork",
    "apps.users",
]

# Aplicaciones de terceros
THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework.authtoken",
    "drf_yasg",
    "corsheaders",
    'django_extensions',
]

# Apps instaladas en total
INSTALLED_APPS = DJANGO_APPS + CUSTOM_APPS + THIRD_PARTY_APPS

# Configuración de JWT
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ]
}

# Personalizacion de expiración de los tokens
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
}

AUTH_USER_MODEL = 'users.CustomUser'  # Ruta para autenticar usuarios




SWAGGER_SETTINGS = {
    'DOC_EXPANSION': 'none'
}


#MIDDLEWARE
# Seguridad y manejo de sesiones
SECURITY_MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',  # Protección contra XSS y uso de HTTPS
    'django.contrib.sessions.middleware.SessionMiddleware',  # Manejo de sesiones
    'django.middleware.common.CommonMiddleware',  # Funciones comunes como redirecciones
]

# Autenticación y protección adicional
AUTHENTICATION_MIDDLEWARE = [
    'django.middleware.csrf.CsrfViewMiddleware',  # Protección contra ataques CSRF
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Manejo de usuarios autenticados
]

# Mensajes y protección de interfaz
UI_PROTECTION_MIDDLEWARE = [
    'django.contrib.messages.middleware.MessageMiddleware',  # Manejo de mensajes para usuarios
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Protección contra clickjacking
]

# Middlewares personalizados para funcionalidades específicas
CUSTOM_MIDDLEWARE = [
    'apps.core.middleware.token_revocation_middleware.TokenRevocationMiddleware',  # Bloquea tokens revocados en todas las vistas protegidas
]

MIDDLEWARE = (
    SECURITY_MIDDLEWARE +
    AUTHENTICATION_MIDDLEWARE +
    UI_PROTECTION_MIDDLEWARE +
    CUSTOM_MIDDLEWARE
)


"""
SECURE_BROWSER_XSS_FILTER = True  # Protege contra XSS en navegadores
SECURE_CONTENT_TYPE_NOSNIFF = True  # Evita que el navegador intente adivinar el tipo de contenido
SECURE_SSL_REDIRECT = False  # Redirige todas las solicitudes HTTP a HTTPS (Activar en Fase Produccion)
SESSION_COOKIE_SECURE = True  # Las cookies solo se envían a través de HTTPS
CSRF_COOKIE_SECURE = True  # La cookie CSRF solo se envía a través de HTTPS
X_FRAME_OPTIONS = 'DENY'  # Bloquea la inclusión del sitio en un iframe (Clickjacking)
"""


ROOT_URLCONF = 'Nuweb24.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates']
        ,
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

WSGI_APPLICATION = 'Nuweb24.wsgi.application'

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

CORS_ALLOW_ALL_ORIGINS = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'Nuweb24',         # Nombre de tu core de datos
        'USER': 'postgres',        # Usuario de la core de datos
        'PASSWORD': 'admin',       # Contraseña del usuario
        'HOST': 'localhost',       # O la dirección IP de tu servidor de core de datos
        'PORT': '5432',            # El puerto por defecto de PostgreSQL es 5432
    }
}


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

# Configuración de archivos estáticos
STATIC_URL = 'static/'

# Configuración de archivos multimedia
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media/')


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Contact us
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = config('EMAIL_HOST_USER') # Remitente
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD')


DEFAULT_FROM_EMAIL = EMAIL_HOST_USER  # Dirección de correo que se usará como "De"


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': 'error.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}

# reCAPTCHA
RECAPTCHA_PUBLIC_KEY = config('RECAPTCHA_PUBLIC_KEY')
RECAPTCHA_PRIVATE_KEY = config('RECAPTCHA_PRIVATE_KEY')