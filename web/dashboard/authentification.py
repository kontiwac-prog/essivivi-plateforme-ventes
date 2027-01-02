"""Connexion en 2 étapes, déconnexion et protection des pages."""
import time

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .api import ErreurAPI, appeler

DUREE_CODE = 300   # secondes


def connexion(request):
    session = request.session
    erreur = ''

    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'identifiants':
                espace = request.POST.get('espace')
                reponse = appeler('POST', '/auth/login', {
                    'email': request.POST.get('email', ''),
                    'mot_de_passe': request.POST.get('mot_de_passe', ''),
                })
                session.flush()
                if reponse.get('access_token'):   # 2FA désactivée
                    return ouvrir_session(request, reponse['access_token'], espace)
                session['attente'] = {
                    'jeton': reponse['pre_auth_token'],
                    'espace': espace,
                    'expire': time.time() + DUREE_CODE,
                }
                return redirect('connexion')

            if action == 'code' and 'attente' in session:
                attente = session['attente']
                reponse = appeler('POST', '/auth/verify-2fa',
                                  {'code': request.POST.get('code', '')}, attente['jeton'])
                return ouvrir_session(request, reponse['access_token'], attente['espace'])

            session.pop('attente', None)   # action "retour"
            return redirect('connexion')
        except ErreurAPI as e:
            erreur = str(e)
            if e.statut == 429:            # trop d'essais : on recommence
                session.pop('attente', None)

    attente = session.get('attente')
    restant = max(0, int(attente['expire'] - time.time())) if attente else 0
    return render(request, 'dashboard/connexion.html', {
        'erreur': erreur,
        'etape_code': bool(attente),
        'restant': restant,
    })


def ouvrir_session(request, jeton, espace):
    profil = appeler('GET', '/auth/me', jeton=jeton)
    request.session.flush()
    if profil['role'] != 'admin':
        return render(request, 'dashboard/connexion.html', {
            'erreur': "Les agents utilisent l'application mobile.",
        })
    request.session['jeton'] = jeton
    request.session['nom'] = f"{profil['prenom']} {profil['nom']}"
    request.session['initiales'] = (profil['prenom'][:1] + profil['nom'][:1]).upper()
    return redirect('admin_tableau_de_bord' if espace == 'admin' else 'tableau_de_bord')


@require_POST
def deconnexion(request):
    request.session.flush()
    return redirect('connexion')

@require_POST
def mot_de_passe(request):
    try:
        appeler('PUT', '/auth/password', {
            'ancien': request.POST.get('ancien', ''),
            'nouveau': request.POST.get('nouveau', ''),
        }, request.session['jeton'])
    except ErreurAPI as e:
        return JsonResponse({'ok': False, 'message': str(e)})
    return JsonResponse({'ok': True, 'message': 'Mot de passe modifié'})

class ConnexionObligatoire:
    """Renvoie vers la page de connexion si le jeton manque ou n'est plus valide."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path not in ('/connexion/', '/deconnexion/'):
            jeton = request.session.get('jeton')
            if not jeton:
                return redirect('connexion')
            try:
                appeler('GET', '/auth/me', jeton=jeton)
            except ErreurAPI as e:
                if e.statut:               # jeton expiré ou compte désactivé
                    request.session.flush()
                return redirect('connexion')
        return self.get_response(request)