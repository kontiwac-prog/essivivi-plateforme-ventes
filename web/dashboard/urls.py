from django.urls import path
from .import views

urlpatterns = [
    path('connexion/', views.connexion, name='connexion'),
    path('', views.tableau_de_bord, name='tableau_de_bord'),
    path('commandes/', views.commandes, name='commandes'),
    path('agents/', views.agents, name='agents'),
    path('clients/', views.clients, name='clients'),
    path('points/', views.points, name='points'),
    path('produits/', views.produits, name='produits'),
    path('rapports/', views.rapports, name='rapports'),
]