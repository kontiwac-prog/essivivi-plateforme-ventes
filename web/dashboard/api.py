"""Appels à l'API FastAPI."""
import json
import urllib.error
import urllib.request

from django.conf import settings


class ErreurAPI(Exception):
    def __init__(self, message, statut=0):
        super().__init__(message)
        self.statut = statut   # 0 = API injoignable


def appeler(methode, chemin, donnees=None, jeton=None):
    requete = urllib.request.Request(settings.API_URL + chemin, method=methode)
    if donnees is not None:
        requete.data = json.dumps(donnees).encode()
        requete.add_header('Content-Type', 'application/json')
    if jeton:
        requete.add_header('Authorization', 'Bearer ' + jeton)
    try:
        with urllib.request.urlopen(requete, timeout=10) as reponse:
            corps = reponse.read()
            return json.loads(corps) if corps else None
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read()).get('detail')
        except (ValueError, AttributeError):
            detail = None
        if not isinstance(detail, str):    # erreur 422 : detail est une liste
            detail = 'Données invalides.'
        raise ErreurAPI(detail, e.code)
    except OSError:
        raise ErreurAPI("Impossible de joindre l'API. Vérifiez qu'elle est démarrée.")