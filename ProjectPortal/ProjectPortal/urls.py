from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from PortalApp.views import custom_login

urlpatterns = [
    path('admin/', admin.site.urls),

    # ✅ Overriding Django's login with our custom one
    path('accounts/login/', custom_login, name='login'),

    # ✅ Keep Django's logout working
    path('accounts/logout/', LogoutView.as_view(), name='logout'),

    # ✅ Include app-specific URLs
    path('', include('PortalApp.urls')),
]

# ✅ Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
