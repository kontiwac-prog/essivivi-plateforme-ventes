def get_statistiques():
    return {'ca_periode':'712 400', 'ca_total':'9 219 500', 'depots':24, 'agents':3, 'meilleur_point':'Restaurant Chez Mama'}

def get_stock_bas():
    produits = [
        {'nom': 'Guinness', 'stock': 96, 'seuil': 120},
        {'nom': 'Castel', 'stock': 260, 'seuil': 100},
    ]
    return [p for p in produits if p['stock'] <= p['seuil']]

def preparer_barres(donnees):
    # Le plus grand montant de la liste
    maximum = max(montant for nom, montant in donnees)
    return [
        {'nom' : nom,
         'montant' : f'{montant:,}'.replace(',', ' '),
         'pourcentage' : round(montant * 100 / maximum)}
        for nom, montant in donnees
    ]
    
def get_evolution_ca():
    jours = [('22/12', 94000), ('23/12', 173200), ('24/12', 36000), ('25/12', 156000),
             ('26/12', 59000), ('27/12', 119000), ('28/12', 75200)]  
    maximum = max(montant for jour, montant in jours)
    return [
        {'jour': jour,
         'montant': montant,
         'hauteur': round(montant * 100 /maximum)}
        for jour, montant in jours
    ]  
    
def get_ventes_agents():
    return preparer_barres([
        ('T. Ngo', 419200),
        ('K. Mbarga', 185200),
        ('M. Tchoumi', 108000)
    ])
    
def get_meilleurs_produits():
    return preparer_barres([
        ('Guinness', 222500),
        ('Bière 33 Export', 220400),
        ('Eau minérale', 187500),
        ('Castel', 82000)
    ])