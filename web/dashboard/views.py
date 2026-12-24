from django.shortcuts import render
from .import services

def tableau_de_bord(request):
    return render(request, 'dashboard/tableau_de_bord.html', {'stats':services.get_statistiques()})