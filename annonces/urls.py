from django.urls import path
from . import views

app_name = 'annonces'

urlpatterns = [
    path('', views.AnnonceListView.as_view(), name='home'),
    path('annonce/creer/', views.AnnonceCreateView.as_view(), name='create'),
    path('mes-favoris/', views.FavorisListView.as_view(), name='mes_favoris'),
    path('annonce/<int:pk>/', views.AnnonceDetailView.as_view(), name='detail'),
    path('annonce/<int:pk>/modifier/', views.AnnonceUpdateView.as_view(), name='update'),
    path('annonce/<int:pk>/supprimer/', views.AnnonceDeleteView.as_view(), name='delete'),
    path('annonce/<int:pk>/favori/', views.ToggleFavoriView.as_view(), name='toggle_favori'),
]
