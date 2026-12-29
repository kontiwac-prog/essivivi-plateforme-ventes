from django.urls import reverse

from .services import get_produits, get_commandes


def notifications(request):
    liste = []
    for p in get_produits():
        if p['stock'] <= p['seuil']:
            liste.append({'texte': f"Stock bas : {p['nom']} ({p['stock']})", 'lien': reverse('produits'), 'produit': p['nom']})
    for c in get_commandes():
        if 'attente' in c['statut'].lower():
            liste.append({'texte': f"Commande {c['ref']} en attente", 'lien': reverse('commandes')})
    return {'notifications': liste}