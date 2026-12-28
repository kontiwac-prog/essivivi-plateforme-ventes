from django.shortcuts import render
from .import services

def tableau_de_bord(request):
    return render(request, 'dashboard/tableau_de_bord.html', {'stats':services.get_statistiques(), 'evolution': services.get_evolution_ca(), 'alertes': services.get_stock_bas(), 'ventes_agents': services.get_ventes_agents(), 'produits_vendus': services.get_meilleurs_produits()})

def en_construction(request, titre):
    return render(request, 'dashboard/en_construction.html', {'titre':titre})