from django.urls import reverse
from .api import ErreurAPI, appeler
from .services import get_produits, get_commandes

def notifications(request):
    # côté administrateur : seulement les comptes bloqués
    if request.path.startswith('/administration/'):
        try:
            comptes = appeler('GET', '/utilisateurs', jeton=request.session.get('jeton'))
        except ErreurAPI:
            comptes = []
        bloques = sum(not c['actif'] for c in comptes)
        liste = []
        if bloques:
            liste.append({'texte': f"{bloques} compte(s) bloqué(s)", 'lien': reverse('admin_utilisateurs')})
        return {'notifications': liste}

    # côté responsable commercial : stocks bas et commandes en attente
    liste = []
    for p in get_produits():
        if p['stock'] <= p['seuil']:
            liste.append({'texte': f"Stock bas : {p['nom']} ({p['stock']})", 'lien': reverse('produits'), 'produit': p['nom']})
    for c in get_commandes():
        if 'attente' in c['statut'].lower():
            liste.append({'texte': f"Commande {c['ref']} en attente", 'lien': reverse('commandes')})
    return {'notifications': liste}