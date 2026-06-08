from django import forms
from .models import Machine, Produit, OrdreFabrication

INPUT_ATTRS  = {'class': 'form-control'}
SELECT_ATTRS = {'class': 'form-control'}


class MachineForm(forms.ModelForm):
    class Meta:
        model  = Machine
        fields = ['nom', 'code', 'capacite_horaire', 'etat']
        widgets = {
            'nom':              forms.TextInput(attrs=INPUT_ATTRS),
            'code':             forms.TextInput(attrs=INPUT_ATTRS),
            'capacite_horaire': forms.NumberInput(attrs=INPUT_ATTRS),
            'etat':             forms.Select(attrs=SELECT_ATTRS),
        }


class ProduitForm(forms.ModelForm):
    class Meta:
        model  = Produit
        fields = ['reference', 'nom', 'temps_cycle_standard']
        widgets = {
            'reference':            forms.TextInput(attrs=INPUT_ATTRS),
            'nom':                  forms.TextInput(attrs=INPUT_ATTRS),
            'temps_cycle_standard': forms.NumberInput(attrs={**INPUT_ATTRS, 'step': '0.1'}),
        }


class OrdreFabricationForm(forms.ModelForm):
    class Meta:
        model  = OrdreFabrication
        fields = [
            'numero', 'produit', 'machine',
            'quantite_prevue','quantite_produite', 'quantite_rebut','date_debut', 'date_fin_prevue', 'date_fin_reelle','statut',
        ]
        widgets = {
            'numero':          forms.TextInput(attrs=INPUT_ATTRS),
            'produit':         forms.Select(attrs=SELECT_ATTRS),
            'machine':         forms.Select(attrs=SELECT_ATTRS),
            'quantite_prevue': forms.NumberInput(attrs=INPUT_ATTRS),
            'quantite_produite': forms.NumberInput(attrs=INPUT_ATTRS),
            'quantite_rebut':  forms.NumberInput(attrs=INPUT_ATTRS),
            'date_debut':      forms.DateTimeInput(attrs={**INPUT_ATTRS, 'type': 'datetime-local'}),
            'date_fin_prevue': forms.DateTimeInput(attrs={**INPUT_ATTRS, 'type': 'datetime-local'}),
            'date_fin_reelle': forms.DateTimeInput(attrs={**INPUT_ATTRS, 'type': 'datetime-local'}),
            'statut':          forms.Select(attrs=SELECT_ATTRS),
        }
        labels = {
            'numero': 'Numéro d\'OF',
            'produit': 'Produit',
            'machine': 'Machine assignée',
            'quantite_prevue': 'Quantité prévue',
            'quantite_produite': 'Quantité produite',
            'quantite_rebut': 'Quantité rebut',
            'date_debut': 'Date / heure de début',
            'date_fin_prevue': 'Date / heure de fin prévue',
            'date_fin_reelle': 'Date / heure de fin réelle',
            'statut': 'Statut',
        }