from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test # user_passes_test ajouté
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Profil
from .forms import ConnexionForm, UserForm, ProfilForm, CreerUtilisateurForm


# ─────────────────────────────────────────────
# Fonction utilitaire pour vérifier l'administrateur
# ─────────────────────────────────────────────
def is_admin(user):
    return user.is_superuser


# ─────────────────────────────────────────────
# Authentification
# ─────────────────────────────────────────────

def connexion(request):
    if request.user.is_authenticated:
        return redirect('production:dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('production:dashboard')
    else:
        form = ConnexionForm()
    return render(request, 'accounts/connexion.html', {'form': form})


def deconnexion(request):
    logout(request)
    return redirect('accounts:connexion')


# ─────────────────────────────────────────────
# Gestion des utilisateurs (Protégé : Admin Seulement)
# ─────────────────────────────────────────────

@login_required
@user_passes_test(is_admin, login_url='production:dashboard')
def liste_utilisateurs(request):
    utilisateurs = User.objects.select_related('profil').order_by('username')
    return render(request, 'accounts/liste_utilisateurs.html',
                  {'utilisateurs': utilisateurs})


@login_required
@user_passes_test(is_admin, login_url='production:dashboard')
def creer_utilisateur(request):
    if request.method == 'POST':
        user_form   = CreerUtilisateurForm(request.POST)
        profil_form = ProfilForm(request.POST)
        if user_form.is_valid() and profil_form.is_valid():
            user   = user_form.save()
            profil = profil_form.save(commit=False)
            profil.user = user
            profil.save()
            messages.success(request, f"Utilisateur {user.username} créé avec succès.")
            return redirect('accounts:liste_utilisateurs')
    else:
        user_form   = CreerUtilisateurForm()
        profil_form = ProfilForm()
    return render(request, 'accounts/form_utilisateur.html', {
        'user_form':   user_form,
        'profil_form': profil_form,
        'titre':       'Nouvel Utilisateur',
    })


@login_required
@user_passes_test(is_admin, login_url='production:dashboard')
def modifier_utilisateur(request, pk):
    user = get_object_or_404(User, pk=pk)
    profil, _ = Profil.objects.get_or_create(user=user)
    if request.method == 'POST':
        user_form   = UserForm(request.POST, instance=user)
        profil_form = ProfilForm(request.POST, instance=profil)
        if user_form.is_valid() and profil_form.is_valid():
            user_form.save()
            profil_form.save()
            messages.success(request, "Utilisateur modifié avec succès.")
            return redirect('accounts:liste_utilisateurs')
    else:
        user_form   = UserForm(instance=user)
        profil_form = ProfilForm(instance=profil)
    return render(request, 'accounts/form_utilisateur.html', {
        'user_form':   user_form,
        'profil_form': profil_form,
        'titre':       f'Modifier — {user.username}',
    })


@login_required
@user_passes_test(is_admin, login_url='production:dashboard')
def supprimer_utilisateur(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"Utilisateur {username} supprimé.")
        return redirect('accounts:liste_utilisateurs')
    return render(request, 'accounts/confirm_delete.html', {
        'objet': user,
        'titre': f'Supprimer — {user.username}',
    })


# ─────────────────────────────────────────────
# Profil personnel (Protégé : Utilisateurs Connectés)
# ─────────────────────────────────────────────

@login_required
def mon_profil(request):
    profil, _ = Profil.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user_form   = UserForm(request.POST, instance=request.user)
        profil_form = ProfilForm(request.POST, instance=profil)
        if user_form.is_valid() and profil_form.is_valid():
            user_form.save()
            profil_form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('accounts:mon_profil')
    else:
        user_form   = UserForm(instance=request.user)
        profil_form = ProfilForm(instance=profil)
    return render(request, 'accounts/mon_profil.html', {
        'user_form':   user_form,
        'profil_form': profil_form,
    })

