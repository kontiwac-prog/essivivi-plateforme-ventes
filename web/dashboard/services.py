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
    
def get_points_carte():
    return [
        {'nom': 'Bar Le Palmier', 'lat': 4.0511, 'lng': 9.7679, 'type': 'point'},
        {'nom': 'Restaurant Chez Mama', 'lat': 4.0180, 'lng': 9.6990, 'type': 'point'},
        {'nom': 'Cafette Du Coin', 'lat': 4.0730, 'lng': 9.6680, 'type': 'point'},
        {'nom': 'Bar La Paix', 'lat': 3.8940, 'lng': 11.5120, 'type': 'point'},
        {'nom': 'K. Mbarga', 'lat': 4.0400, 'lng': 9.7400, 'type': 'agent'},
        {'nom': 'M. Tchoumi', 'lat': 3.8667, 'lng': 11.5167, 'type': 'agent'},
        {'nom': 'T. Ngo', 'lat': 4.0300, 'lng': 9.6900, 'type': 'agent'},
    ]

def get_performance_agents():
    return[
        {'nom': 'T. Ngo', 'zone': 'Douala', 'depots': 12, 'montant': '419 200'},
        {'nom': 'K. Mbarga', 'zone': 'Douala', 'depots': 8, 'montant': '185 200'},
        {'nom': 'M. Tchoumi', 'zone': 'Yaoundé', 'depots': 4, 'montant': '108 000'},
    ]
    
def get_agents():
    return [{'id': '1', 'nom': 'K. Mbarga'},
            {'id': '2', 'nom': 'M. Tchoumi'},
            {'id': '3', 'nom': 'T. Ngo'}]
    
def get_zones():
    return ['Douala', 'Yaoundé']

def get_commandes():
    commandes = [
        {'ref': 'CMD-041', 'date': '28/12/2026', 'client': 'Bar Le Palmier', 'agent': '', 'statut': 'En attente',
         'lignes': [{'produit': 'Bière 33 Export', 'qte': 24, 'prix': 1900},
                    {'produit': 'Guinness', 'qte': 12, 'prix': 2500},
                    {'produit': 'Eau minérale', 'qte': 6, 'prix': 1500}]},
        {'ref': 'CMD-040', 'date': '28/12/2026', 'client': 'Restaurant Chez Mama', 'agent': 'K. Mbarga', 'statut': 'Confirmée',
         'lignes': [{'produit': 'Guinness', 'qte': 12, 'prix': 2500},
                    {'produit': 'Castel', 'qte': 6, 'prix': 2000}]},
        {'ref': 'CMD-039', 'date': '27/12/2026', 'client': 'Bar La Paix', 'agent': 'M. Tchoumi', 'statut': 'Livrée',
         'lignes': [{'produit': 'Castel', 'qte': 18, 'prix': 2000}]},
    ]
    for c in commandes:
        total = sum(l['qte'] * l['prix'] for l in c['lignes'])
        c['total'] = f'{total:,}'.replace(',', ' ')
    return commandes

def get_suivi_agents():
    return [
        {'id': '1', 'nom': 'K. Mbarga', 'zone': 'Douala', 'depots': 8, 'montant': '185 200',
         'tel': '+237 6 90 11 22 33', 'lat': 4.0511, 'lng': 9.7679, 'vu': 'il y a 5 min', 'statut': 'Actif',
         'derniers': [{'date': '28/12', 'point': 'Bar Le Palmier', 'montant': '45 600'}]},
        {'id': '2', 'nom': 'M. Tchoumi', 'zone': 'Yaoundé', 'depots': 4, 'montant': '108 000',
         'tel': '+237 6 91 22 33 44', 'lat': 3.8667, 'lng': 11.5167, 'vu': 'il y a 18 min', 'statut': 'Actif',
         'derniers': [{'date': '27/12', 'point': 'Bar La Paix', 'montant': '36 000'}]},
        {'id': '3', 'nom': 'T. Ngo', 'zone': 'Douala', 'depots': 12, 'montant': '419 200',
         'tel': '+237 6 92 33 44 55', 'lat': 4.0300, 'lng': 9.6900, 'vu': 'il y a 1 h', 'statut': 'Actif',
         'derniers': [{'date': '28/12', 'point': 'Cafette Du Coin', 'montant': '22 800'}]},
    ]
    
def get_clients():
    return [
        {'id': 1, 'nom': 'Bar Le Palmier', 'tel': '+237 6 99 00 11 22', 'adresse': 'Akwa, Douala',
         'depots': 9, 'ca': '268 400', 'dernier': '28/12', 'type': 'Bar', 'gps': '4.0511, 9.7679',
         'produits': preparer_barres([('Guinness', 150000), ('Bière 33 Export', 118400)])},
        {'id': 2, 'nom': 'Restaurant Chez Mama', 'tel': '+237 6 77 22 33 44', 'adresse': 'Bonapriso, Douala',
         'depots': 7, 'ca': '231 000', 'dernier': '28/12', 'type': 'Restaurant', 'gps': '4.0180, 9.6990',
         'produits': preparer_barres([('Bière 33 Export', 140000), ('Castel', 91000)])},
        {'id': 3, 'nom': 'Cafette Du Coin', 'tel': '+237 6 55 66 77 88', 'adresse': 'Bonabéri, Douala',
         'depots': 5, 'ca': '133 000', 'dernier': '27/12', 'type': 'Cafette', 'gps': '4.0730, 9.6680',
         'produits': preparer_barres([('Eau minérale', 90000), ('Guinness', 43000)])},
        {'id': 4, 'nom': 'Bar La Paix', 'tel': '+237 6 70 12 34 56', 'adresse': 'Bastos, Yaoundé',
         'depots': 3, 'ca': '80 000', 'dernier': '27/12', 'type': 'Bar', 'gps': '3.8940, 11.5120',
         'produits': preparer_barres([('Castel', 80000)])},
    ]