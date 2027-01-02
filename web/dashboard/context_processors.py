from django.urls import reverse

from .api import ErreurAPI, appeler
from .views import SEUIL_STOCK


def notifications(request):
    jeton = request.session.get('jeton')
    if not jeton:                                   # page de connexion
        return {'notifications': []}
    liste = []
    try:
        # côté administrateur : les comptes bloqués
        if request.path.startswith('/administration/'):
            bloques = sum(not c['actif'] for c in appeler('GET', '/utilisateurs', jeton=jeton))
            if bloques:
                liste.append({'texte': f"{bloques} compte(s) bloqué(s)", 'lien': reverse('admin_utilisateurs')})
        # côté responsable commercial : les stocks bas
        else:
            for b in appeler('GET', '/boissons', jeton=jeton):
                if b['stock'] <= SEUIL_STOCK:
                    liste.append({'texte': f"Stock bas : {b['nom']} ({b['stock']})",
                                  'lien': reverse('produits'), 'produit': b['nom']})
    except ErreurAPI:
        pass
    return {'notifications': liste}