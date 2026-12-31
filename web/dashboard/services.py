def get_statistiques():
    return {'ca_periode':'712 400', 'ca_total':'9 219 500', 'depots':24, 'agents':3, 'meilleur_point':'Restaurant Chez Mama'}

def get_stock_bas():
    return [p for p in get_produits() if p['stock'] <= p['seuil']]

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
         'depots': 9, 'ca': '268 400', 'dernier': '28/12/2026', 'type': 'Bar', 'gps': '4.0511, 9.7679',
         'produits': preparer_barres([('Guinness', 150000), ('Bière 33 Export', 118400)])},
        {'id': 2, 'nom': 'Restaurant Chez Mama', 'tel': '+237 6 77 22 33 44', 'adresse': 'Bonapriso, Douala',
         'depots': 7, 'ca': '231 000', 'dernier': '28/12/2026', 'type': 'Restaurant', 'gps': '4.0180, 9.6990',
         'produits': preparer_barres([('Bière 33 Export', 140000), ('Castel', 91000)])},
        {'id': 3, 'nom': 'Cafette Du Coin', 'tel': '+237 6 55 66 77 88', 'adresse': 'Bonabéri, Douala',
         'depots': 5, 'ca': '133 000', 'dernier': '27/12/2026', 'type': 'Cafette', 'gps': '4.0730, 9.6680',
         'produits': preparer_barres([('Eau minérale', 90000), ('Guinness', 43000)])},
        {'id': 4, 'nom': 'Bar La Paix', 'tel': '+237 6 70 12 34 56', 'adresse': 'Bastos, Yaoundé',
         'depots': 3, 'ca': '80 000', 'dernier': '27/12/2026', 'type': 'Bar', 'gps': '3.8940, 11.5120',
         'produits': preparer_barres([('Castel', 80000)])},
    ]
    
def get_points():
    # plus tard : GET sur l'API
    return [
        {'id': 1, 'nom': 'Bar Le Palmier', 'type': 'Bar', 'zone': 'Douala', 'adresse': 'Akwa, Douala',
         'lat': 4.0511, 'lng': 9.7679, 'ca': 268400},
        {'id': 2, 'nom': 'Restaurant Chez Mama', 'type': 'Restaurant', 'zone': 'Douala', 'adresse': 'Bonapriso, Douala',
         'lat': 4.0180, 'lng': 9.6990, 'ca': 231000},
        {'id': 3, 'nom': 'Cafette Du Coin', 'type': 'Cafette', 'zone': 'Douala', 'adresse': 'Bonabéri, Douala',
         'lat': 4.0730, 'lng': 9.6680, 'ca': 133000},
        {'id': 4, 'nom': 'Bar La Paix', 'type': 'Bar', 'zone': 'Yaoundé', 'adresse': 'Bastos, Yaoundé',
         'lat': 3.8940, 'lng': 11.5120, 'ca': 80000},
    ]
    
def get_derniers_depots():
    # clé = id du client ; chaque dépôt : (date, produit, quantité, montant)
    return {
        1: [('28/12/2026', 'Bière 33 Export', 24, '45 600'), ('26/12/2026', 'Guinness', 12, '30 000')],
        2: [('28/12/2026', 'Castel', 18, '36 000'), ('25/12/2026', 'Bière 33 Export', 12, '22 800')],
        3: [('27/12/2026', 'Eau minérale', 10, '15 000'), ('23/12/2026', 'Guinness', 8, '20 000')],
        4: [('27/12/2026', 'Castel', 18, '36 000')],
    }
    
def get_produits():
    return [
        {'id': 1, 'nom': 'Bière 33 Export', 'categorie': 'Bières', 'prix': 1900, 'stock': 420, 'seuil': 150},
        {'id': 2, 'nom': 'Guinness', 'categorie': 'Bières', 'prix': 2500, 'stock': 96, 'seuil': 120},
        {'id': 3, 'nom': 'Castel', 'categorie': 'Bières', 'prix': 2000, 'stock': 260, 'seuil': 100},
        {'id': 4, 'nom': 'Eau minérale (pack)', 'categorie': 'Eaux', 'prix': 1500, 'stock': 40, 'seuil': 80},
    ]

def get_stock_agents():
    return {
        '1': {1: 48, 2: 24, 3: 36},
        '2': {1: 30, 3: 24, 4: 12},
        '3': {2: 12, 4: 20},
    }
    
def get_mouvements():
    return [
        {'date': '28/12/2026', 'produit': 'Castel', 'type': 'Entrée', 'qte': 100, 'agent': ''},
        {'date': '27/12/2026', 'produit': 'Guinness', 'type': 'Sortie', 'qte': 48, 'agent': ''},
    ]
    
def get_ventes():
    from datetime import date, timedelta

    def jour(n):   # la date d'il y a n jours
        return (date.today() - timedelta(days=n)).isoformat()

    return [
        {'date': jour(1), 'point': 'Bar Le Palmier', 'agent': 'K. Mbarga', 'zone': 'Douala', 'produit': 'Bière 33 Export', 'qte': 24, 'montant': 45600},
        {'date': jour(1), 'point': 'Restaurant Chez Mama', 'agent': 'T. Ngo', 'zone': 'Douala', 'produit': 'Eau minérale (pack)', 'qte': 10, 'montant': 15000},
        {'date': jour(2), 'point': 'Bar La Paix', 'agent': 'M. Tchoumi', 'zone': 'Yaoundé', 'produit': 'Guinness', 'qte': 12, 'montant': 30000},
        {'date': jour(3), 'point': 'Cafette Du Coin', 'agent': 'K. Mbarga', 'zone': 'Douala', 'produit': 'Castel', 'qte': 36, 'montant': 72000},
        {'date': jour(6), 'point': 'Bar Le Palmier', 'agent': 'T. Ngo', 'zone': 'Douala', 'produit': 'Guinness', 'qte': 24, 'montant': 60000},
    ]
    
def get_utilisateurs():
    return [
        {'nom': 'K. Mbarga', 'email': 'k.mbarga@essivivi.cm', 'telephone': '+237 6 90 11 22 33', 'role': 'Agent', 'zone': 'Douala', 'statut': 'Actif'},
        {'nom': 'M. Tchoumi', 'email': 'm.tchoumi@essivivi.cm', 'telephone': '+237 6 91 22 33 44', 'role': 'Agent', 'zone': 'Yaoundé', 'statut': 'Actif'},
        {'nom': 'T. Ngo', 'email': 't.ngo@essivivi.cm', 'telephone': '+237 6 92 33 44 55', 'role': 'Agent', 'zone': 'Douala', 'statut': 'Actif'},
        {'nom': 'J. Nkoulou', 'email': 'j.nkoulou@essivivi.cm', 'telephone': '+237 6 93 44 55 66', 'role': 'Responsable', 'zone': 'Douala', 'statut': 'Actif'},
        {'nom': 'Admin', 'email': 'admin@essivivi.cm', 'telephone': '+237 6 94 55 66 77', 'role': 'Administrateur', 'zone': 'Douala', 'statut': 'Actif'},
    ]