from pathlib import Path

import environ
from django.urls import reverse_lazy

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, "insecure-default-key-change-in-production"),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1", "testserver"]),
    ADMIN_URL_PATH=(str, "manage/"),
    CSRF_TRUSTED_ORIGINS=(list, []),
)

env_file = BASE_DIR / ".env"
if env_file.exists():
    environ.Env.read_env(env_file)

DEBUG = env.bool("DEBUG", default=False)
SECRET_KEY = env("SECRET_KEY")
ALLOWED_HOSTS = env.list(
    "ALLOWED_HOSTS", default=["localhost", "127.0.0.1", "testserver"]
)
ADMIN_URL_PATH = env("ADMIN_URL_PATH", default="manage/")
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

INSTALLED_APPS = [
    # Unfold admin theme must be before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.import_export",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "solo",
    "adminsortable2",
    "import_export",
    "axes",
    # Sinha Motors apps
    "apps.core.apps.CoreConfig",
    "apps.cms.apps.CmsConfig",
    "apps.inventory.apps.InventoryConfig",
    "apps.leads.apps.LeadsConfig",
    "apps.blog.apps.BlogConfig",
    "apps.seo.apps.SeoConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "apps.seo.middleware.RedirectMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",
]

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

# Login rate-limiting (django-axes)
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1  # Hours
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_CALLABLE = None
AXES_VERBOSE = False

# Solo singleton cache
SOLO_CACHE = "default"
SOLO_CACHE_TIMEOUT = 300

ROOT_URLCONF = "config.urls"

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
                "apps.core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Dhaka"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Unfold configuration with Sinha Motors branding
UNFOLD = {
    "SITE_TITLE": "Sinha Motors Admin",
    "SITE_HEADER": "Sinha Motors",
    "SITE_SUBHEADER": "Corporate Dashboard",
    "SITE_SYMBOL": "speed",
    "DASHBOARD_CALLBACK": "apps.core.dashboard.dashboard_callback",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "primary": {
            "50": "253 231 232",
            "100": "250 197 199",
            "200": "244 143 147",
            "300": "238 88 95",
            "400": "232 40 48",
            "500": "242 59 68",
            "600": "225 15 26",
            "700": "185 12 21",
            "800": "146 10 17",
            "900": "118 8 14",
            "950": "65 2 6",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Inventory",
                "separator": True,
                "items": [
                    {
                        "title": "Cars",
                        "icon": "directions_car",
                        "link": reverse_lazy("admin:inventory_car_changelist"),
                    },
                    {
                        "title": "Brands",
                        "icon": "stars",
                        "link": reverse_lazy("admin:inventory_brand_changelist"),
                    },
                    {
                        "title": "Car Models",
                        "icon": "category",
                        "link": reverse_lazy("admin:inventory_carmodel_changelist"),
                    },
                    {
                        "title": "Body Types",
                        "icon": "local_shipping",
                        "link": reverse_lazy("admin:inventory_bodytype_changelist"),
                    },
                    {
                        "title": "Features",
                        "icon": "tune",
                        "link": reverse_lazy("admin:inventory_feature_changelist"),
                    },
                ],
            },
            {
                "title": "Homepage",
                "separator": True,
                "items": [
                    {
                        "title": "Hero Slides",
                        "icon": "view_carousel",
                        "link": reverse_lazy("admin:cms_heroslide_changelist"),
                    },
                    {
                        "title": "Home Sections",
                        "icon": "dashboard_customize",
                        "link": reverse_lazy("admin:cms_homesection_changelist"),
                    },
                    {
                        "title": "Value Propositions",
                        "icon": "verified_user",
                        "link": reverse_lazy("admin:cms_valueprop_changelist"),
                    },
                    {
                        "title": "Showroom Stats",
                        "icon": "query_stats",
                        "link": reverse_lazy("admin:cms_stat_changelist"),
                    },
                    {
                        "title": "Testimonials",
                        "icon": "rate_review",
                        "link": reverse_lazy("admin:cms_testimonial_changelist"),
                    },
                ],
            },
            {
                "title": "Content",
                "separator": True,
                "items": [
                    {
                        "title": "Services",
                        "icon": "build",
                        "link": reverse_lazy("admin:cms_service_changelist"),
                    },
                    {
                        "title": "Blog Posts",
                        "icon": "article",
                        "link": reverse_lazy("admin:blog_post_changelist"),
                    },
                    {
                        "title": "Static Pages",
                        "icon": "description",
                        "link": reverse_lazy("admin:core_page_changelist"),
                    },
                    {
                        "title": "Team Members",
                        "icon": "badge",
                        "link": reverse_lazy("admin:cms_teammember_changelist"),
                    },
                    {
                        "title": "FAQs",
                        "icon": "quiz",
                        "link": reverse_lazy("admin:cms_faq_changelist"),
                    },
                ],
            },
            {
                "title": "Leads & CRM",
                "separator": True,
                "items": [
                    {
                        "title": "All Inquiries",
                        "icon": "contact_phone",
                        "link": reverse_lazy("admin:leads_lead_changelist"),
                        "badge": "apps.leads.admin.get_new_leads_badge",
                    },
                ],
            },
            {
                "title": "Settings",
                "separator": True,
                "items": [
                    {
                        "title": "Site Settings",
                        "icon": "settings",
                        "link": reverse_lazy("admin:core_sitesettings_changelist"),
                    },
                    {
                        "title": "SEO Redirects",
                        "icon": "alt_route",
                        "link": reverse_lazy("admin:seo_redirect_changelist"),
                    },
                ],
            },
            {
                "title": "Users & Access",
                "separator": True,
                "items": [
                    {
                        "title": "Staff Accounts",
                        "icon": "manage_accounts",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": "Roles & Groups",
                        "icon": "admin_panel_settings",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
        ],
    },
}
