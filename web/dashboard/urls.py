from django.urls import path
from .import views, authentification

urlpatterns = [
    path('connexion/', authentification.connexion, name='connexion'),
    path('deconnexion/', authentification.deconnexion, name='deconnexion'),
    path('profil/mot-de-passe/', authentification.mot_de_passe, name='mot_de_passe'),
    
    # Responsable commercial
    path('', views.tableau_de_bord, name='tableau_de_bord'),
    path('commandes/', views.commandes, name='commandes'),
    path('agents/', views.agents, name='agents'),
    path('clients/', views.clients, name='clients'),
    path('points/', views.points, name='points'),
    path('produits/', views.produits, name='produits'),
    path('rapports/', views.rapports, name='rapports'),
    
    # Administrateur
    path('administration/tableau_de_bord/', views.admin_tableau_de_bord, name='admin_tableau_de_bord'),
    path('administration/utilisateurs/', views.admin_utilisateurs, name='admin_utilisateurs'),
    path('administration/clients/', views.admin_clients, name='admin_clients'),
    path('administration/points/', views.admin_points, name='admin_points'),
    path('administration/produits/', views.admin_produits, name='admin_produits'),
    path('administration/parametres/', views.admin_parametres, name='admin_parametres'),
]