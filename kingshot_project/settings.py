import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Charge les variables depuis le fichier .env s'il existe
load_dotenv(BASE_DIR / '.env')

# Remplacez vos anciennes lignes SECRET_KEY, DEBUG et ALLOWED_HOSTS par :
SECRET_KEY = os.getenv('SECRET_KEY', 'cle-par-defaut-de-secours')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",  # <-- Pour le filtre humanize dans les templates
    # Applications KingShot Suite
    "apps.accounts",
    "apps.events",
    "apps.progression",
    "apps.gear",
    "apps.alliance",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "kingshot_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.events.context_processors.evenements_actifs_context",
                "core.context_processors.alertes_joueur",
                "apps.alliance.context_processors.notification_maj_kingtrack",
                "apps.alliance.context_processors.config_serveur_context",
            ],
        },
    },
]


WSGI_APPLICATION = "kingshot_project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_USER_MODEL = "accounts.MembreAlliance"
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/accounts/profil/"
LOGOUT_REDIRECT_URL = "/accounts/login/"

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
