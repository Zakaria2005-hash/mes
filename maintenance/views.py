from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count
from .models import Panne, PlanMaintenance
from .forms import PanneForm, PlanMaintenanceForm
from production.models import Machine


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────

def dashboard(request):
    pannes = Panne.objects.select_related('machine')
    plans  = PlanMaintenance.objects.select_related('machine')
    context = {
        'total_pannes':    pannes.count(),
        'pannes_actives':  pannes.filter(resolue=False).count(),
        'pannes_resolues': pannes.filter(resolue=True).count(),
        'plans_en_retard': sum(1 for p in plans if p.est_en_retard),
        'pannes_recentes': pannes.order_by('-date_debut')[:5],
        'plans_a_venir':   plans.filter(statut__in=['PLANIFIE', 'EN_COURS']).order_by('date_prevue')[:5],
        'causes_stats':    pannes.values('cause').annotate(nb=Count('id')).order_by('-nb'),
        'machines':        Machine.objects.all(),
    }
    return render(request, 'maintenance/dashboard.html', context)


# ─────────────────────────────────────────────
# Pannes
# ─────────────────────────────────────────────

def liste_pannes(request):
    pannes = Panne.objects.select_related('machine').order_by('-date_debut')
    return render(request, 'maintenance/pannes.html', {'pannes': pannes})


def ajouter_panne(request):
    if request.method == 'POST':
        form = PanneForm(request.POST)
        if form.is_valid():
            panne = form.save()
            if not panne.resolue:
                panne.machine.etat = 'PANNE'
                panne.machine.save()
            return redirect('maintenance:liste_pannes')
    else:
        form = PanneForm()
    return render(request, 'maintenance/form_panne.html',
                  {'form': form, 'titre': 'Déclarer une Panne'})


def modifier_panne(request, pk):
    panne = get_object_or_404(Panne, pk=pk)
    if request.method == 'POST':
        form = PanneForm(request.POST, instance=panne)
        if form.is_valid():
            panne = form.save()
            if panne.resolue:
                panne.machine.etat = 'DISPO'
                panne.machine.save()
            return redirect('maintenance:liste_pannes')
    else:
        form = PanneForm(instance=panne)
    return render(request, 'maintenance/form_panne.html',
                  {'form': form, 'titre': f'Modifier Panne — {panne.machine.nom}'})


def supprimer_panne(request, pk):
    panne = get_object_or_404(Panne, pk=pk)
    if request.method == 'POST':
        panne.delete()
        return redirect('maintenance:liste_pannes')
    return render(request, 'maintenance/confirm_delete.html',
                  {'objet': panne, 'titre': f'Supprimer Panne — {panne.machine.nom}'})


# ─────────────────────────────────────────────
# Plans Maintenance
# ─────────────────────────────────────────────

def liste_plans(request):
    plans = PlanMaintenance.objects.select_related('machine').order_by('date_prevue')
    return render(request, 'maintenance/plans.html', {'plans': plans})


def ajouter_plan(request):
    if request.method == 'POST':
        form = PlanMaintenanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('maintenance:liste_plans')
    else:
        form = PlanMaintenanceForm()
    return render(request, 'maintenance/form_plan.html',
                  {'form': form, 'titre': 'Nouveau Plan de Maintenance'})


def modifier_plan(request, pk):
    plan = get_object_or_404(PlanMaintenance, pk=pk)
    if request.method == 'POST':
        form = PlanMaintenanceForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            return redirect('maintenance:liste_plans')
    else:
        form = PlanMaintenanceForm(instance=plan)
    return render(request, 'maintenance/form_plan.html',
                  {'form': form, 'titre': f'Modifier — {plan.titre}'})


def supprimer_plan(request, pk):
    plan = get_object_or_404(PlanMaintenance, pk=pk)
    if request.method == 'POST':
        plan.delete()
        return redirect('maintenance:liste_plans')
    return render(request, 'maintenance/confirm_delete.html',
                  {'objet': plan, 'titre': f'Supprimer Plan — {plan.titre}'})