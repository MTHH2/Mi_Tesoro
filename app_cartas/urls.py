from django.urls import path
from . import views

app_name = 'cartas'

urlpatterns = [
    path('', views.listado, name='listado'),
    path('subir/', views.subir, name='subir'),
    path('imagen/<int:carta_id>/', views.imagen, name='imagen'),
    path('editar/<int:carta_id>/', views.editar, name='editar'),
    path('eliminar/<int:carta_id>/', views.eliminar, name='eliminar'),
]
