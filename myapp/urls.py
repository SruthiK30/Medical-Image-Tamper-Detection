from django.urls import path
from . import views

urlpatterns = [
    path('', views.lamp_view, name='lamp_page'),
    path('retrieve/', views.get_image, name='retrieve'),
    path('stored/', views.stored_page, name='stored_page'),
]