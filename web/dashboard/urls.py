from django.urls import path
from .import views

urlpatterns = [
    path('', views.tableau_de_bord, name='tableau_de_bord'),
    path('commandes/', views.en_construction, {'titre': 'Commandes'}, name='commandes'),
    path('agents/', views.en_construction, {'titre': 'Suivi des agents'}, name='agents'),
    path('clients/', views.en_construction, {'titre': 'Suivi des clients'}, name='clients'),
    path('points/', views.en_construction, {'titre': 'Points de dépôt'}, name='points'),
    path('produits/', views.en_construction, {'titre': 'Produits & stocks'}, name='produits'),
    path('rapports/', views.en_construction, {'titre': 'Rapports'}, name='rapports'),
]