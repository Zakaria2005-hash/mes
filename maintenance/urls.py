from django.urls import path
from . import views

app_name = 'maintenance'

urlpatterns = [
    path('',                          views.dashboard,      name='dashboard'),
    path('pannes/',                   views.liste_pannes,   name='liste_pannes'),
    path('pannes/add/',               views.ajouter_panne,  name='ajouter_panne'),
    path('pannes/<int:pk>/edit/',     views.modifier_panne, name='modifier_panne'),
    path('pannes/<int:pk>/delete/',   views.supprimer_panne,name='supprimer_panne'),
    path('plans/',                    views.liste_plans,    name='liste_plans'),
    path('plans/add/',                views.ajouter_plan,   name='ajouter_plan'),
    path('plans/<int:pk>/edit/',      views.modifier_plan,  name='modifier_plan'),
    path('plans/<int:pk>/delete/',    views.supprimer_plan, name='supprimer_plan'),
]