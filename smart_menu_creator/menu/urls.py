# menu/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('editor/<int:template_id>/', views.editor, name='editor'),
    path('preview/<int:menu_id>/', views.preview, name='preview'),
    path('download/pdf/<int:menu_id>/', views.download_pdf, name='download_pdf'),
    path('download/image/<int:menu_id>/', views.download_image, name='download_image'),
    path('share/<int:menu_id>/', views.share_menu, name='share_menu'),
    path('save-settings/<int:menu_id>/', views.save_menu_settings, name='save_settings'),
]