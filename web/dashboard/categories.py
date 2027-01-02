"""Catégories de produits : l'API ne les gère pas, on les garde dans un fichier du site."""
import json

from django.conf import settings

FICHIER = settings.BASE_DIR / 'categories.json'
DEPART = ['Bières', 'Eaux', 'Jus', 'Sucreries']


def lire():
    try:
        return json.loads(FICHIER.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return list(DEPART)


def ecrire(noms):
    FICHIER.write_text(json.dumps(sorted(set(noms)), ensure_ascii=False), encoding='utf-8')