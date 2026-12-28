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

def commandes(request):
    statut = request.GET.get('statut', '')
    liste = services.get_commandes()
    if statut:
        liste = [c for c in liste if c['statut'] == statut]

    couleurs = {'En attente': 'bg-amber-100 text-amber-800',
                'Confirmée': 'bg-blue-100 text-blue-800',
                'En livraison': 'bg-violet-100 text-violet-800',
                'Livrée': 'bg-emerald-100 text-emerald-800',
                'Annulée': 'bg-red-100 text-red-800'}
    for c in liste:
        c['couleur'] = couleurs.get(c['statut'], '')           # couleur du badge
        c['modifiable'] = c['statut'] in ('En attente', 'Confirmée')
        for l in c['lignes']:
            l['sous_total'] = l['qte'] * l['prix']             # pour le détail

    return render(request, 'dashboard/commandes.html', {
        'commandes': liste, 'statut': statut, 'statuts': list(couleurs)})
    
def agents(request):
    filtres = {'periode': request.GET.get('periode', '7'),
               'agent': request.GET.get('agent', ''),
               'zone': request.GET.get('zone', '')}
    liste = services.get_suivi_agents()
    if filtres['agent']:
        liste = [a for a in liste if a['id'] == filtres['agent']]
    if filtres['zone']:
        liste = [a for a in liste if a['zone'] == filtres['zone']]
    points = [{'nom': a['nom'], 'lat': a['lat'], 'lng': a['lng'], 'type': 'agent'} for a in liste]
    return render(request, 'dashboard/agents.html', {
        'liste': liste, 'filtres': filtres, 'points_carte': points,
        'agents': services.get_agents(), 'zones': services.get_zones()})
    
def clients(request):
    liste = services.get_clients()
    commandes = services.get_commandes()
    for c in liste:    # on rattache à chaque client ses commandes
        c['commandes'] = [x for x in commandes if x['client'] == c['nom']]
    return render(request, 'dashboard/clients.html', {'liste': liste})