from django.urls import path
from . import views

app_name = 'poemas'

urlpatterns = [
    path('', views.listado, name='listado'),
    path('categoria/<int:categoria_id>/', views.por_categoria, name='por_categoria'),
    path('favorito/<int:poema_id>/', views.cambiar_favorito, name='cambiar_favorito'),
]