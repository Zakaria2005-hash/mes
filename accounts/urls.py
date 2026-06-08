from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # ─────────────────────────────────────────────
    # Authentification
    # ─────────────────────────────────────────────
    path('connexion/',              views.connexion,             name='connexion'),
    path('deconnexion/',            views.deconnexion,           name='deconnexion'),

    # ─────────────────────────────────────────────
    # Gestion utilisateurs
    # ─────────────────────────────────────────────
    path('',                        views.liste_utilisateurs,    name='liste_utilisateurs'),
    path('add/',                    views.creer_utilisateur,     name='creer_utilisateur'),
    path('<int:pk>/edit/',          views.modifier_utilisateur,  name='modifier_utilisateur'),
    path('<int:pk>/delete/',        views.supprimer_utilisateur, name='supprimer_utilisateur'),

    # ─────────────────────────────────────────────
    # Profil personnel
    # ─────────────────────────────────────────────
    path('profil/',                 views.mon_profil,            name='mon_profil'),
]