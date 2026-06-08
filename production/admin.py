from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Produit, Machine, OrdreFabrication, ProductionRecord


class ProductionRecordInline(admin.TabularInline):
    model  = ProductionRecord
    extra  = 1
    fields = ('timestamp', 'quantite_produite', 'quantite_rebut', 'temps_cycle_reel')


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display  = ('nom', 'code', 'etat_colore', 'capacite_horaire')
    list_filter   = ('etat',)
    search_fields = ('nom', 'code')

    def etat_colore(self, obj):
        couleurs = {
            'DISPO':       ('green',  '●'),
            'EN_MARCHE':   ('#3b82f6','▶'),
            'PANNE':       ('red',    '✖'),
            'MAINTENANCE': ('orange', '⚙'),
        }
        color, icon = couleurs.get(obj.etat, ('gray', '●'))
        return format_html('<span style="color:{}; font-weight:600;">{} {}</span>',
                           color, icon, obj.get_etat_display())
    etat_colore.short_description = "État"


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display  = ('reference', 'nom', 'temps_cycle_standard')
    search_fields = ('reference', 'nom')


@admin.register(OrdreFabrication)
class OrdreFabricationAdmin(admin.ModelAdmin):
    list_display        = ('numero', 'produit_link', 'machine_link', 'statut_colore',
                           'quantite_prevue', 'quantite_produite', 'taux_rendement',
                           'taux_qualite', 'retard', 'date_debut', 'date_fin_prevue')
    list_select_related = ('produit', 'machine')
    list_filter         = ('statut', 'machine')
    search_fields       = ('numero', 'produit__nom', 'machine__nom')
    ordering            = ('-date_debut',)
    inlines             = [ProductionRecordInline]

    def produit_link(self, obj):
        url = reverse('admin:production_produit_change', args=[obj.produit.pk])
        return format_html('<a href="{}">{}</a>', url, obj.produit.nom)
    produit_link.short_description = "Produit"

    def machine_link(self, obj):
        url = reverse('admin:production_machine_change', args=[obj.machine.pk])
        return format_html('<a href="{}">{}</a>', url, obj.machine.nom)
    machine_link.short_description = "Machine"

    def statut_colore(self, obj):
        couleurs = {
            'PENDING':     'gray',    'PLANNED':     '#3b82f6',
            'IN_PROGRESS': '#10b981', 'ON_HOLD':     '#f59e0b',
            'COMPLETED':   '#0f172a', 'CANCELLED':   '#ef4444',
        }
        return format_html('<span style="color:{}; font-weight:600;">{}</span>',
                           couleurs.get(obj.statut, 'gray'), obj.get_statut_display())
    statut_colore.short_description = "Statut"

    def taux_rendement(self, obj):
        return f"{obj.rendement_pct} %"
    taux_rendement.short_description = "Rendement"

    def taux_qualite(self, obj):
        return f"{obj.qualite_pct} %"
    taux_qualite.short_description = "Qualité"

    def retard(self, obj):
        return obj.est_en_retard
    retard.boolean = True
    retard.short_description = "Retard"


@admin.register(ProductionRecord)
class ProductionRecordAdmin(admin.ModelAdmin):
    list_display  = ('ordre_fabrication', 'timestamp', 'quantite_produite',
                     'quantite_rebut', 'temps_cycle_reel')
    list_filter   = ('ordre_fabrication__statut',)
    ordering      = ('-timestamp',)

