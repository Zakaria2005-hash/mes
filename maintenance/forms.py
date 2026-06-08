from django import forms
from .models import Panne, PlanMaintenance

INPUT_ATTRS  = {'class': 'form-control'}
SELECT_ATTRS = {'class': 'form-control'}


class PanneForm(forms.ModelForm):
    class Meta:
        model  = Panne
        fields = ['machine', 'date_debut', 'date_fin', 'cause',
                  'description', 'action_corrective', 'resolue']
        widgets = {
            'machine':           forms.Select(attrs=SELECT_ATTRS),
            'date_debut':        forms.DateTimeInput(attrs={**INPUT_ATTRS, 'type': 'datetime-local'}),
            'date_fin':          forms.DateTimeInput(attrs={**INPUT_ATTRS, 'type': 'datetime-local'}),
            'cause':             forms.Select(attrs=SELECT_ATTRS),
            'description':       forms.Textarea(attrs={**INPUT_ATTRS, 'rows': 3}),
            'action_corrective': forms.Textarea(attrs={**INPUT_ATTRS, 'rows': 3}),
            'resolue':           forms.CheckboxInput(),
        }
        labels = {
            'machine':           'Machine concernée',
            'date_debut':        'Date / heure début panne',
            'date_fin':          'Date / heure fin panne',
            'cause':             'Cause de la panne',
            'description':       'Description',
            'action_corrective': 'Action corrective',
            'resolue':           'Panne résolue',
        }


class PlanMaintenanceForm(forms.ModelForm):
    class Meta:
        model  = PlanMaintenance
        fields = ['machine', 'titre', 'description', 'periodicite',
                  'date_prevue', 'date_realisee', 'statut', 'technicien', 'duree_prevue_h']
        widgets = {
            'machine':        forms.Select(attrs=SELECT_ATTRS),
            'titre':          forms.TextInput(attrs=INPUT_ATTRS),
            'description':    forms.Textarea(attrs={**INPUT_ATTRS, 'rows': 3}),
            'periodicite':    forms.Select(attrs=SELECT_ATTRS),
            'date_prevue':    forms.DateInput(attrs={**INPUT_ATTRS, 'type': 'date'}),
            'date_realisee':  forms.DateInput(attrs={**INPUT_ATTRS, 'type': 'date'}),
            'statut':         forms.Select(attrs=SELECT_ATTRS),
            'technicien':     forms.TextInput(attrs=INPUT_ATTRS),
            'duree_prevue_h': forms.NumberInput(attrs={**INPUT_ATTRS, 'step': '0.5'}),
        }
        labels = {
            'machine':        'Machine',
            'titre':          "Titre de l'intervention",
            'description':    'Description',
            'periodicite':    'Périodicité',
            'date_prevue':    'Date prévue',
            'date_realisee':  'Date réalisée',
            'statut':         'Statut',
            'technicien':     'Technicien responsable',
            'duree_prevue_h': 'Durée prévue (heures)',
        }