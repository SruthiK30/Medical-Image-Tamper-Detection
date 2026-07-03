from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from myapp import views   # ✅ IMPORTANT

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main app routes
    path('', include('myapp.urls')),

    # 🔥 Retrieve image route
    path("retrieve/", views.get_image, name="retrieve"),
]

# Serve media files (images)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)