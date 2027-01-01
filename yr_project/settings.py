import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
TESTING = os.environ.get("YR_TESTING") == "1"
DEBUG = TESTING and os.environ.get("DEBUG") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    if not TESTING:
        raise RuntimeError("Configure DJANGO_SECRET_KEY securely before deployment")
    SECRET_KEY = "local-fixture-only-secret-not-for-production"
ALLOWED_HOSTS = ["radhekunjika.vercel.app"] + [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS","").split(",") if h.strip()]
if os.environ.get("VERCEL_URL"): ALLOWED_HOSTS.append(os.environ["VERCEL_URL"])
if TESTING: ALLOWED_HOSTS += ["testserver","localhost","127.0.0.1"]
INSTALLED_APPS = ['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','yr_app']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF = 'yr_project.urls'
TEMPLATES = [{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'yr_project.wsgi.application'
DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'fixture.sqlite3'}} if TESTING else {'default':{'ENGINE':'django.db.backends.postgresql','NAME':os.environ.get('DB_NAME'),'USER':os.environ.get('DB_USER'),'PASSWORD':os.environ.get('DB_PASSWORD'),'HOST':os.environ.get('DB_HOST'),'PORT':os.environ.get('DB_PORT'),'OPTIONS':{'sslmode':'require'}}}
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR/'staticfiles'
SESSION_COOKIE_SECURE = not TESTING
CSRF_COOKIE_SECURE = not TESTING
SECURE_SSL_REDIRECT = not TESTING
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO','https')
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000 if not TESTING else 0
AUTH_PASSWORD_VALIDATORS = [{'NAME':'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},{'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator'},{'NAME':'django.contrib.auth.password_validation.CommonPasswordValidator'},{'NAME':'django.contrib.auth.password_validation.NumericPasswordValidator'}]
LOGIN_URL = '/admin/login/'
DATA_UPLOAD_MAX_MEMORY_SIZE=1048576
FILE_UPLOAD_MAX_MEMORY_SIZE=5242880

STATICFILES_DIRS = [BASE_DIR/'static']
