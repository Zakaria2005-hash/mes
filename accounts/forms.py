from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Profil

INPUT_ATTRS  = {'class': 'form-control'}
SELECT_ATTRS = {'class': 'form-control'}


class ConnexionForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={**INPUT_ATTRS, 'placeholder': "Nom d'utilisateur"}),
        label="Nom d'utilisateur"
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={**INPUT_ATTRS, 'placeholder': 'Mot de passe'}),
        label="Mot de passe"
    )


class UserForm(forms.ModelForm):
    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'email', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs=INPUT_ATTRS),
            'last_name':  forms.TextInput(attrs=INPUT_ATTRS),
            'email':      forms.EmailInput(attrs=INPUT_ATTRS),
            'username':   forms.TextInput(attrs=INPUT_ATTRS),
        }
        labels = {
            'first_name': 'Prénom',
            'last_name':  'Nom',
            'email':      'Email',
            'username':   "Nom d'utilisateur",
        }


class ProfilForm(forms.ModelForm):
    class Meta:
        model  = Profil
        fields = ['role', 'telephone', 'department']
        widgets = {
            'role':       forms.Select(attrs=SELECT_ATTRS),
            'telephone':  forms.TextInput(attrs=INPUT_ATTRS),
            'department': forms.TextInput(attrs=INPUT_ATTRS),
        }
        labels = {
            'role':       'Rôle',
            'telephone':  'Téléphone',
            'department': 'Département',
        }


class CreerUtilisateurForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs=INPUT_ATTRS)
    )
    password2 = forms.CharField(
        label='Confirmer le mot de passe',
        widget=forms.PasswordInput(attrs=INPUT_ATTRS)
    )

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'username', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs=INPUT_ATTRS),
            'last_name':  forms.TextInput(attrs=INPUT_ATTRS),
            'username':   forms.TextInput(attrs=INPUT_ATTRS),
            'email':      forms.EmailInput(attrs=INPUT_ATTRS),
        }
        labels = {
            'first_name': 'Prénom',
            'last_name':  'Nom',
            'username':   "Nom d'utilisateur",
            'email':      'Email',
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user