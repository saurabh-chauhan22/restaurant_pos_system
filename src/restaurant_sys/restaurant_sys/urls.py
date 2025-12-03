"""
URL configuration for restaurant_sys project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.contrib.auth import views as auth_views
from authentication import views as auth_views_custom  # to avoid conflict with django auth_views

# Send permission denials to our custom view
handler403 = "authentication.views.permission_denied"


urlpatterns = [
    # Django admin
    path("admin/", admin.site.urls),

    # Your existing apps
    path("", include(("dashboard.urls", "dashboard"), namespace="dashboard")),          # home/dashboard
    path("menu/", include("menu.urls")),          # menu app
    path("orders/", include("orders.urls")),      # orders app
    path("payments/", include("payments.urls")),  # payments app
    path("tables/", include("tables.urls")),      # tables app
   
    # ---- Auth endpoints ----
    # Simple login/logout using Django’s built-ins.
    # Use templates/login.html for the login form.
    path("login/",  auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # optional: also mount signup at root
    # path("signup/", auth_views_custom.signup, name="signup"),  # root-level signup
   # path("signup/", include(("authentication.urls", "authentication"), namespace="auth_root")),

    # All role-protected views from your authentication app
    path("auth/", include(("authentication.urls", "authentication"), namespace="auth")),
    
]

# Debug toolbar (unchanged)
if settings.DEBUG and "debug_toolbar" in settings.INSTALLED_APPS:
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]

from django.conf import settings
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
