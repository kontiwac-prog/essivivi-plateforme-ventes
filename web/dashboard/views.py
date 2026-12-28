from django.shortcuts import render
from .import services

def tableau_de_bord(request):
    filtres = {
        'periode': request.GET.get('periode', '7'),   # '7' par défaut
        'agent': request.GET.get('agent', ''),        # '' = tous
        'zone': request.GET.get('zone', ''),
        'du': request.GET.get('du', ''),
        'au': request.GET.get('au', ''),
    }
    return render(request, 'dashboard/tableau_de_bord.html', 
                  {'stats':services.get_statistiques(), 
                   'evolution': services.get_evolution_ca(), 
                   'filtres': filtres, 
                   'alertes': services.get_stock_bas(), 
                   'ventes_agents': services.get_ventes_agents(), 
                   'produits_vendus': services.get_meilleurs_produits(), 
                   'performances':services.get_performance_agents(), 
                   'points_carte': services.get_points_carte(),
                   'agents': services.get_agents(),
                   'zones': services.get_zones(),})

def en_construction(request, titre):
    return render(request, 'dashboard/en_construction.html', {'titre':titre})