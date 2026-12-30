from django.urls import path
from .import views

urlpatterns = [
    path('connexion/', views.connexion, name='connexion'),
    
    # Responsable commercial
    path('', views.tableau_de_bord, name='tableau_de_bord'),
    path('commandes/', views.commandes, name='commandes'),
    path('agents/', views.agents, name='agents'),
    path('clients/', views.clients, name='clients'),
    path('points/', views.points, name='points'),
    path('produits/', views.produits, name='produits'),
    path('rapports/', views.rapports, name='rapports'),
    
    # Administrateur
    path('administration/tableau_de_bord/', views.admin_page, {'titre': 'Tableau de bord'}, name='admin_tableau_de_bord'),
    path('administration/utilisateurs/', views.admin_utilisateurs, name='admin_utilisateurs'),
    path('administration/clients/', views.admin_page, {'titre': 'Clients'}, name='admin_clients'),
    path('administration/points/', views.admin_page, {'titre': 'Points de dépôt'}, name='admin_points'),
    path('administration/produits/', views.admin_page, {'titre': 'Catalogue produits'}, name='admin_produits'),
    path('administration/parametres/', views.admin_page, {'titre': 'Paramètres'}, name='admin_parametres'),
]