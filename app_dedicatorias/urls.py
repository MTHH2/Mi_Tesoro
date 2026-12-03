from django.urls import path
from . import views

app_name = 'dedicatorias'

urlpatterns = [
    path('', views.listado, name='listado'),
    path('registrar/', views.registrar, name='registrar'),
    path('cancelar/<int:dedicatoria_id>/', views.cancelar, name='cancelar'),
]