
from django.urls import path
from . import views

app_name = 'production'

urlpatterns = [

    # ─────────────────────────────────────────────
    # Dashboard
    # ─────────────────────────────────────────────
    path('',                                views.dashboard,        name='dashboard'),

    # ─────────────────────────────────────────────
    # Ordres de Fabrication
    # ─────────────────────────────────────────────
    path('orders/',                         views.liste_of,         name='liste_of'),
    path('orders/add/',                     views.ajouter_of,       name='ajouter_of'),
    path('orders/<int:pk>/edit/',           views.modifier_of,      name='modifier_of'),
    path('orders/<int:pk>/delete/',         views.supprimer_of,     name='supprimer_of'),

    # ─────────────────────────────────────────────
    # Machines
    # ─────────────────────────────────────────────
    path('machines/',                       views.liste_machines,   name='liste_machines'),
    path('machines/add/',                   views.ajouter_machine,  name='ajouter_machine'),
    path('machines/<int:pk>/edit/',         views.modifier_machine, name='modifier_machine'),

    # ─────────────────────────────────────────────
    # Produits
    # ─────────────────────────────────────────────
    path('produits/',                       views.liste_produits,   name='liste_produits'),
    path('produits/add/',                   views.ajouter_produit,  name='ajouter_produit'),
    path('produits/<int:pk>/edit/',         views.modifier_produit, name='modifier_produit'),

]