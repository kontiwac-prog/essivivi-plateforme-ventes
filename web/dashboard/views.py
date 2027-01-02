from django.contrib import messages
from django.shortcuts import redirect, render
from .import categories, services
from .api import ErreurAPI, appeler
from .services import get_produits, get_stock_agents, get_agents, get_mouvements, get_ventes, get_zones
from datetime import date, datetime, timedelta


def tableau_de_bord(request):
    filtres = {
        'periode': request.GET.get('periode', '7'),
        'agent': request.GET.get('agent', ''),
        'zone': request.GET.get('zone', ''),
        'du': request.GET.get('du', ''),
        'au': request.GET.get('au', ''),
    }

    # 1. les dates de début et de fin selon la période
    aujourdhui = date.today()
    jours = {'1': 1, '7': 7, '30': 30, '90': 90}.get(filtres['periode'], 7)
    du = (aujourdhui - timedelta(days=jours - 1)).isoformat()
    au = aujourdhui.isoformat()
    if filtres['periode'] == 'mois':
        du = aujourdhui.replace(day=1).isoformat()
    if filtres['periode'] == 'perso':
        du = filtres['du'] or du
        au = filtres['au'] or au

    # 2. le filtre envoie l'id de l'agent, les ventes contiennent son nom
    noms = {a['id']: a['nom'] for a in get_agents()}
    agent = noms.get(filtres['agent'], '')

    # 3. on filtre par agent et zone, puis par période
    toutes = [v for v in get_ventes()
              if (not agent or v['agent'] == agent)
              and (not filtres['zone'] or v['zone'] == filtres['zone'])]
    ventes = [v for v in toutes if du <= v['date'] <= au]

    # 4. tous les blocs sont calculés à partir des ventes filtrées
    def cumul(cle):
        totaux = {}
        for v in ventes:
            totaux[v[cle]] = totaux.get(v[cle], 0) + v['montant']
        return sorted(totaux.items(), key=lambda x: x[1], reverse=True)

    def argent(n):
        return f'{n:,}'.replace(',', ' ')

    def barres(donnees):
        return services.preparer_barres(donnees) if donnees else []

    par_point = cumul('point')
    par_agent = cumul('agent')

    stats = {
        'ca_periode': argent(sum(v['montant'] for v in ventes)),
        'ca_total': argent(sum(v['montant'] for v in toutes)),
        'depots': len(ventes),
        'agents': len(par_agent),
        'meilleur_point': par_point[0][0] if par_point else '—',
    }

    par_jour = sorted(cumul('date'))
    maximum = max((m for j, m in par_jour), default=1)
    evolution = [{'jour': fr(j)[:5], 'montant': m, 'hauteur': round(m * 100 / maximum)}
                 for j, m in par_jour]

    performances = [{'nom': nom,
                     'zone': ', '.join(sorted({v['zone'] for v in ventes if v['agent'] == nom})),
                     'depots': sum(1 for v in ventes if v['agent'] == nom),
                     'montant': argent(montant)}
                    for nom, montant in par_agent]

    visibles = {v['point'] for v in ventes} | {v['agent'] for v in ventes}
    points_carte = [p for p in services.get_points_carte() if p['nom'] in visibles]

    return render(request, 'dashboard/tableau_de_bord.html', {
        'stats': stats,
        'evolution': evolution,
        'filtres': filtres,
        'alertes': services.get_stock_bas(),
        'ventes_agents': barres(par_agent),
        'produits_vendus': barres(cumul('produit')[:4]),
        'performances': performances,
        'points_carte': points_carte,
        'agents': get_agents(),
        'zones': get_zones(),
    })
    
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
        'commandes': liste, 'statut': statut, 'agents': get_agents(), 'statuts': list(couleurs)})
    
def agents(request):
    filtres = {'periode': request.GET.get('periode', '7'),
               'agent': request.GET.get('agent', ''),
               'zone': request.GET.get('zone', ''),
               'du': request.GET.get('du', ''),
               'au': request.GET.get('au', '')}

    # dates de début et de fin
    aujourdhui = date.today()
    jours = 30 if filtres['periode'] == '30' else 7
    du = (aujourdhui - timedelta(days=jours - 1)).isoformat()
    au = aujourdhui.isoformat()
    if filtres['periode'] == 'perso':
        du = filtres['du'] or du
        au = filtres['au'] or au
    ventes = [v for v in get_ventes() if du <= v['date'] <= au]

    liste = services.get_suivi_agents()
    if filtres['agent']:
        liste = [a for a in liste if a['id'] == filtres['agent']]
    if filtres['zone']:
        liste = [a for a in liste if a['zone'] == filtres['zone']]
    for a in liste:
        siennes = [v for v in ventes if v['agent'] == a['nom']]
        a['depots'] = len(siennes)
        a['montant'] = f"{sum(v['montant'] for v in siennes):,}".replace(',', ' ')
    liste = [a for a in liste if a['depots'] > 0]    # masque les agents sans vente

    points = [{'nom': a['nom'], 'lat': a['lat'], 'lng': a['lng'], 'type': 'agent'} for a in liste]
    return render(request, 'dashboard/agents.html', {
        'liste': liste, 'filtres': filtres, 'points_carte': points,
        'agents': services.get_agents(), 'zones': services.get_zones()})
    
def milliers(nombre):
    return f'{round(nombre):,}'.replace(',', ' ')

def clients(request):
    jeton = request.session['jeton']
    points = appeler('GET', '/points-depot', jeton=jeton)
    depots = appeler('GET', '/depots', jeton=jeton)      # du plus récent au plus ancien
    boissons = {b['id']: b['nom'] for b in appeler('GET', '/boissons', jeton=jeton)}

    liste = []
    for c in appeler('GET', '/clients', jeton=jeton):
        ses_points = [p for p in points if p['client_id'] == c['id']]
        numeros = {p['id'] for p in ses_points}
        ses_depots = [d for d in depots if d['point_depot_id'] in numeros]

        achats, derniers, dates = {}, [], []
        for d in ses_depots:
            jour = datetime.fromisoformat(d['date_heure']).strftime('%d/%m/%Y')
            dates.append(jour)
            for l in d['lignes']:
                produit = boissons.get(l['boisson_id'], '—')
                montant = round(l['quantite'] * l['prix_unitaire'])
                achats[produit] = achats.get(produit, 0) + montant
                derniers.append((jour, produit, l['quantite'], milliers(montant)))

        meilleurs = sorted(achats.items(), key=lambda a: a[1], reverse=True)[:5]
        liste.append({
            'id': c['id'],
            'nom': f"{c['prenom']} {c['nom']}".strip(),
            'tel': c['telephone'],
            'adresse': c['adresse'],
            'depots': len(ses_depots),
            'ca': milliers(sum(d['montant_percu'] for d in ses_depots)),
            'dernier': dates[0] if dates else '—',
            'points': [{'nom': p['nom'], 'type': p['type'].capitalize(),
                        'gps': f"{p['latitude']}, {p['longitude']}"} for p in ses_points],
            'produits': services.preparer_barres(meilleurs) if meilleurs else [],
            'derniers': derniers[:5],
            'commandes': [],      # l'API n'a pas encore de commandes
        })
    return render(request, 'dashboard/clients.html', {'liste': liste})

def points(request):
    filtres = {'periode': request.GET.get('periode', '7'),
               'agent': request.GET.get('agent', ''),
               'zone': request.GET.get('zone', ''),
               'du': request.GET.get('du', ''),
               'au': request.GET.get('au', '')}

    # dates de début et de fin
    aujourdhui = date.today()
    jours = 30 if filtres['periode'] == '30' else 7
    du = (aujourdhui - timedelta(days=jours - 1)).isoformat()
    au = aujourdhui.isoformat()
    if filtres['periode'] == 'perso':
        du = filtres['du'] or du
        au = filtres['au'] or au

    noms = {a['id']: a['nom'] for a in services.get_agents()}
    agent = noms.get(filtres['agent'], '')    # le filtre envoie l'id
    ventes = [v for v in get_ventes()
              if du <= v['date'] <= au and (not agent or v['agent'] == agent)]

    liste = services.get_points()
    if filtres['zone']:
        liste = [p for p in liste if p['zone'] == filtres['zone']]
    for p in liste:
        p['ca'] = sum(v['montant'] for v in ventes if v['point'] == p['nom'])
        liste = [p for p in liste if p['ca'] > 0]
    liste.sort(key=lambda p: p['ca'], reverse=True)    # le plus rentable en premier
    for p in liste:
        p['montant'] = f"{p['ca']:,}".replace(',', ' ')

    carte = [{'nom': p['nom'], 'lat': p['lat'], 'lng': p['lng'], 'type': 'point'} for p in liste]
    return render(request, 'dashboard/points.html', {
        'liste': liste, 'filtres': filtres, 'points_carte': carte,
        'agents': services.get_agents(), 'zones': services.get_zones()})
        
def produits(request):
    if request.method == 'POST':
        admin_produits(request)        # même traitement que côté administrateur
        return redirect('produits')

    jeton = request.session['jeton']
    liste, par_categorie = [], {}
    for nom in categories.lire():
        par_categorie[nom] = {'entrepot': 0, 'agents': '—', 'total': 0}

    boissons = appeler('GET', '/boissons', jeton=jeton)
    for b in boissons:
        liste.append({
            'nom': b['nom'],
            'categorie': b['type_boisson'],
            'prix': round(b['prix_unitaire']),
            'stock': b['stock'],
            'agents': '—',                  # l'API ne donne pas le stock des agents
            'total': b['stock'],
            'seuil': SEUIL_STOCK,
            'rupture': b['stock'] <= SEUIL_STOCK,
        })
        c = par_categorie.setdefault(b['type_boisson'], {'entrepot': 0, 'agents': '—', 'total': 0})
        c['entrepot'] += b['stock']
        c['total'] += b['stock']

    # les derniers mouvements sont les dépôts enregistrés par les agents
    noms = {b['id']: b['nom'] for b in boissons}
    agents = {u['id']: f"{u['prenom']} {u['nom']}"
              for u in appeler('GET', '/utilisateurs', jeton=jeton)}
    mouvements = []
    for d in appeler('GET', '/depots', jeton=jeton):
        jour = datetime.fromisoformat(d['date_heure']).strftime('%d/%m/%Y')
        for l in d['lignes']:
            mouvements.append({'date': jour, 'produit': noms.get(l['boisson_id'], '—'), 'type': 'Dépôt',
                               'qte': l['quantite'], 'agent': agents.get(d['agent_id'], '—')})

    entrepot = sum(p['stock'] for p in liste)
    valeur = sum(p['stock'] * p['prix'] for p in liste)
    cartes = [
        ('Stock total (unités)', entrepot),
        ('En entrepôt', entrepot),
        ('Chez les agents', '—'),
        ('Valeur du stock', milliers(valeur) + ' FCFA'),
    ]
    return render(request, 'dashboard/produits.html', {
        'cartes': cartes,
        'produits': liste,
        'fichier': 'stock',
        'categories': par_categorie,
        'lignes_agents': [],
        'mouvements': mouvements[:10],
    })
     
def fr(iso):   # 2026-12-29 devient 29/12/2026
    return '/'.join(reversed(iso.split('-')))


def rapports(request):
    periodes = [('1', "Aujourd'hui"), ('7', '7 derniers jours'), ('30', '30 derniers jours'),
                ('mois', 'Ce mois'), ('90', '90 derniers jours'), ('perso', 'Personnalisée')]
    types = [('ventes', 'Ventes détaillées'), ('agents', 'Performance des agents'),
             ('points', 'Rentabilité des points'), ('produits', 'Ventes par produit')]

    periode = request.GET.get('periode', '7')
    type_rapport = request.GET.get('type', 'ventes')
    agent = request.GET.get('agent', '')
    zone = request.GET.get('zone', '')

    aujourdhui = date.today()
    jours = {'1': 1, '7': 7, '30': 30, '90': 90}.get(periode, 7)
    du = (aujourdhui - timedelta(days=jours - 1)).isoformat()
    au = aujourdhui.isoformat()
    if periode == 'mois':
        du = aujourdhui.replace(day=1).isoformat()
    if periode == 'perso':
        du = request.GET.get('du') or du
        au = request.GET.get('au') or au

    ventes = [
        v for v in get_ventes()
        if du <= v['date'] <= au
        and (not agent or v['agent'] == agent) and (not zone or v['zone'] == zone)
    ]

    if type_rapport == 'ventes':
        entetes = ['Date', 'Point', 'Agent', 'Produit', 'Qté', 'Montant']
        lignes = [[fr(v['date']), v['point'], v['agent'], v['produit'], v['qte'], v['montant']] for v in ventes]
    else:
        cle = {'agents': 'agent', 'points': 'point'}.get(type_rapport, 'produit')
        groupes = {}
        for v in ventes:
            g = groupes.setdefault(v[cle], [0, 0, 0])
            g[0] += 1
            g[1] += v['qte']
            g[2] += v['montant']
        entetes = ['Nom', 'Dépôts', 'Quantité', 'Montant']
        lignes = [[nom, *g] for nom, g in sorted(groupes.items(), key=lambda x: x[1][2], reverse=True)]

    return render(request, 'dashboard/rapports.html', {
        'filtres': {'periode': periode, 'type': type_rapport, 'agent': agent, 'zone': zone, 'du': du, 'au': au},
        'periodes': periodes,
        'types': types,
        'titre': dict(types).get(type_rapport, 'Ventes détaillées'),
        'du_fr': fr(du),
        'au_fr': fr(au),
        'agents': get_agents(),
        'zones': get_zones(),
        'entetes': entetes,
        'lignes': lignes,
    })
    
def admin_page(request, titre):
    return render(request, 'dashboard/admin_page.html', {'titre': titre})

def admin_utilisateurs(request):
    jeton = request.session['jeton']
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'statut':          # bloquer ou débloquer
                actif = request.POST.get('actif') == '1'
                for i in request.POST.get('ids', '').split(','):
                    appeler('PATCH', f'/utilisateurs/{int(i)}', {'actif': actif}, jeton)
                messages.success(request, 'Compte débloqué' if actif else 'Compte(s) bloqué(s)')
            elif action == 'mdp':           # nouveau mot de passe temporaire
                appeler('PATCH', f"/utilisateurs/{int(request.POST['ids'])}",
                        {'mot_de_passe': request.POST.get('mot_de_passe', '')}, jeton)
                messages.success(request, 'Mot de passe réinitialisé')
            elif action == 'modifier':
                compte = {c: request.POST.get(c, '') for c in ['prenom', 'nom', 'telephone']}
                compte['matricule'] = request.POST.get('matricule') or None
                appeler('PATCH', f"/utilisateurs/{int(request.POST['id'])}", compte, jeton)
                messages.success(request, 'Compte modifié')
            else:                           # création
                champs = ['prenom', 'nom', 'email', 'telephone', 'mot_de_passe', 'role']
                compte = {c: request.POST.get(c, '') for c in champs}
                compte['matricule'] = request.POST.get('matricule') or None
                appeler('POST', '/utilisateurs', compte, jeton)
                messages.success(request, 'Compte créé')
        except ErreurAPI as e:
            messages.error(request, str(e))
        return redirect('admin_utilisateurs')

    comptes = appeler('GET', '/utilisateurs', jeton=jeton)
    roles = {'admin': 'Administrateur', 'agent': 'Agent'}
    utilisateurs = [{
        'id': c['id'],
        'nom': f"{c['prenom']} {c['nom']}",
        'prenom': c['prenom'],
        'famille': c['nom'],
        'matricule': c['matricule'] or '',
        'email': c['email'],
        'telephone': c['telephone'],
        'role': roles[c['role']],
        'zone': '—',
        'statut': 'Actif' if c['actif'] else 'Bloqué',
    } for c in comptes]
    return render(request, 'dashboard/admin_utilisateurs.html', {
        'utilisateurs': utilisateurs,
        'zones': get_zones(),
        'cartes': ['Comptes', 'Actifs', 'Bloqués'],
    })
    
    
def admin_tableau_de_bord(request):
    comptes = appeler('GET', '/utilisateurs', jeton=request.session['jeton'])
    bloques = sum(not c['actif'] for c in comptes)
    cartes = [    # (libellé, valeur, page ouverte au clic)
        ('Comptes', len(comptes), 'admin_utilisateurs'),
        ('Comptes bloqués', bloques, 'admin_utilisateurs'),
        ('Clients', len(appeler('GET', '/clients', jeton=request.session['jeton'])), 'admin_clients'),
        ('Produits', len(appeler('GET', '/boissons', jeton=request.session['jeton'])), 'admin_produits'),
        ('Produits', len(get_produits()), 'admin_produits'),
    ]
    roles = [(nom, sum(c['role'] == code for c in comptes))
             for code, nom in (('agent', 'Agent'), ('admin', 'Administrateur'))]
    return render(request, 'dashboard/admin_tableau_de_bord.html', {'cartes': cartes, 'roles': roles})

def admin_clients(request):
    jeton = request.session['jeton']
    if request.method == 'POST':
        client = {c: request.POST.get(c, '') for c in ['prenom', 'nom', 'telephone', 'adresse']}
        try:
            if request.POST.get('id'):      # modification
                appeler('PUT', f"/clients/{int(request.POST['id'])}", client, jeton)
                messages.success(request, 'Client modifié')
            else:                           # ajout
                appeler('POST', '/clients', client, jeton)
                messages.success(request, 'Client ajouté')
        except ErreurAPI as e:
            messages.error(request, str(e))
        return redirect('admin_clients')

    clients = [{
        'id': c['id'],
        'nom': f"{c['prenom']} {c['nom']}".strip(),
        'prenom': c['prenom'],
        'famille': c['nom'],
        'tel': c['telephone'],
        'adresse': c['adresse'],
        'statut': '—',
    } for c in appeler('GET', '/clients', jeton=jeton)]
    return render(request, 'dashboard/admin_clients.html', {'clients': clients})

def admin_points(request):
    jeton = request.session['jeton']
    if request.method == 'POST':
        champs = ['nom', 'type', 'latitude', 'longitude', 'adresse', 'client_id']
        try:
            appeler('POST', '/points-depot', {c: request.POST.get(c, '') for c in champs}, jeton)
            messages.success(request, 'Point ajouté')
        except ErreurAPI as e:
            messages.error(request, str(e))
        return redirect('admin_points')

    clients = [{'id': c['id'], 'nom': f"{c['prenom']} {c['nom']}".strip()}
               for c in appeler('GET', '/clients', jeton=jeton)]
    noms = {c['id']: c['nom'] for c in clients}
    points = [{
        'nom': p['nom'],
        'type': p['type'].capitalize(),
        'client': noms.get(p['client_id'], '—'),
        'adresse': p['adresse'],
        'lat': p['latitude'],
        'lng': p['longitude'],
    } for p in appeler('GET', '/points-depot', jeton=jeton)]
    return render(request, 'dashboard/admin_points.html', {'points': points, 'clients': clients})
    
SEUIL_STOCK = 100    # l'API n'a pas de seuil : le même pour tous les produits

def admin_produits(request):
    jeton = request.session['jeton']
    boissons = appeler('GET', '/boissons', jeton=jeton)
    utilisees = [b['type_boisson'] for b in boissons if b['type_boisson']]
    toutes = sorted(set(categories.lire()) | set(utilisees))

    if request.method == 'POST':
        action = request.POST.get('action')
        if action:                          # gestion des catégories
            ancien = request.POST.get('ancien', '')
            nom = request.POST.get('nom', '').strip()
            autres = [c for c in toutes if c != ancien]
            if ancien and ancien in utilisees:
                messages.error(request, 'Catégorie utilisée par un produit : impossible de la changer')
            elif action == 'supprimer':
                categories.ecrire(autres)
                messages.success(request, 'Catégorie supprimée')
            elif not nom or nom.lower() in [c.lower() for c in autres]:
                messages.error(request, 'Nom vide ou catégorie déjà existante')
            else:                           # ajouter ou modifier
                categories.ecrire(autres + [nom])
                messages.success(request, 'Catégorie enregistrée')
        else:                               # ajout d'un produit
            champs = ['nom', 'type_boisson', 'prix_unitaire', 'stock']
            try:
                appeler('POST', '/boissons', {c: request.POST.get(c, '') for c in champs}, jeton)
                messages.success(request, 'Produit ajouté')
            except ErreurAPI as e:
                messages.error(request, str(e))
        return redirect('admin_produits')

    produits = [{
        'nom': b['nom'],
        'categorie': b['type_boisson'],
        'prix': b['prix_unitaire'],
        'stock': b['stock'],
        'seuil': SEUIL_STOCK,
    } for b in boissons]
    return render(request, 'dashboard/admin_produits.html', {
        'produits': produits,
        'categories': toutes,
        'liste_categories': [{'nom': c, 'nombre': utilisees.count(c)} for c in toutes]})
    
def admin_parametres(request):
    # valeurs de démonstration, plus tard lues depuis l'API
    p = {'entreprise': 'ESSIVIVI-Sarl', 'devise': 'FCFA', 'validite': 300, 'tentatives': 5}
    return render(request, 'dashboard/admin_parametres.html', {'p': p, 'devises': ['FCFA', 'EUR', 'USD']})