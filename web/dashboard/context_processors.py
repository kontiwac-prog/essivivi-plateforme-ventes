from . import services

def notifications(request):
    notes = [f"Stock bas : {p['nom']}" for p in services.get_stock_bas()]
    notes += [f"{c['ref']} en attente" for c in services.get_commandes() if c['statut'] == 'En attente']
    return {'notifications': notes}