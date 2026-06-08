from django.contrib import admin
from django.utils.html import format_html
from .models import PredictionRetard, AlerteProduction


@admin.register(PredictionRetard)
class PredictionRetardAdmin(admin.ModelAdmin):
    list_display  = ('ordre_fabrication', 'probabilite_colore', 'niveau_risque',
                     'charge_machine', 'disponibilite_machine', 'date_prediction')
    list_filter   = ('niveau_risque',)
    search_fields = ('ordre_fabrication__numero',)
    ordering      = ('-probabilite_retard',)

    def probabilite_colore(self, obj):
        couleurs = {
            'CRITIQUE': '#ef4444',
            'ELEVE':    '#f59e0b',
            'MOYEN':    '#3b82f6',
            'FAIBLE':   '#10b981',
        }
        color = couleurs.get(obj.niveau_risque, '#64748b')
        return format_html(
            '<span style="color:{}; font-weight:700;">{:.1f}%</span>',
            color, obj.probabilite_retard
        )
    probabilite_colore.short_description = "Probabilité"


@admin.register(AlerteProduction)
class AlerteProductionAdmin(admin.ModelAdmin):
    list_display  = ('message', 'gravite_colore', 'ordre_fabrication',
                     'est_resolue', 'date_creation')
    list_filter   = ('gravite', 'est_resolue')
    search_fields = ('message',)
    ordering      = ('-date_creation',)
    actions       = ['marquer_resolues']

    def gravite_colore(self, obj):
        couleurs = {
            'CRITICAL': '#ef4444',
            'MEDIUM':   '#f59e0b',
            'LOW':      '#10b981',
        }
        return format_html(
            '<span style="color:{}; font-weight:700;">{}</span>',
            couleurs.get(obj.gravite, '#64748b'),
            obj.get_gravite_display()
        )
    gravite_colore.short_description = "Gravité"

    def marquer_resolues(self, request, queryset):
        queryset.update(est_resolue=True)
    marquer_resolues.short_description = "Marquer comme résolues"
