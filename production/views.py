from django.shortcuts import render, redirect, get_object_or_404
from .models import OrdreFabrication, Machine, Produit
from .forms import MachineForm, ProduitForm, OrdreFabricationForm


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────

def dashboard(request):
    ofs = OrdreFabrication.objects.select_related('produit', 'machine')
    context = {
        'total_orders':       ofs.count(),
        'orders_in_progress': ofs.filter(statut='IN_PROGRESS').count(),
        'orders_completed':   ofs.filter(statut='COMPLETED').count(),
        'orders_delayed':     sum(1 for o in ofs if o.est_en_retard),
        'total_production':   sum(o.quantite_produite for o in ofs),
        'recent_orders':      ofs.order_by('-date_debut')[:5],
        'machines':           Machine.objects.all(),
    }
    return render(request, 'production/dashboard.html', context)


# ─────────────────────────────────────────────
# Ordres de Fabrication
# ─────────────────────────────────────────────

def liste_of(request):
    ofs = OrdreFabrication.objects.select_related('produit', 'machine').order_by('-date_debut')
    return render(request, 'production/orders.html', {'ofs': ofs})


def ajouter_of(request):
    if request.method == 'POST':
        form = OrdreFabricationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('production:liste_of')
    else:
        form = OrdreFabricationForm()
    return render(request, 'production/form_of.html', {
        'form':  form,
        'titre': 'Nouvel Ordre de Fabrication',
    })


def modifier_of(request, pk):
    of = get_object_or_404(OrdreFabrication, pk=pk)
    if request.method == 'POST':
        form = OrdreFabricationForm(request.POST, instance=of)
        if form.is_valid():
            form.save()
            return redirect('production:liste_of')
    else:
        form = OrdreFabricationForm(instance=of)
    return render(request, 'production/form_of.html', {
        'form':  form,
        'titre': f'Modifier OF — {of.numero}',
    })


def supprimer_of(request, pk):
    of = get_object_or_404(OrdreFabrication, pk=pk)
    if request.method == 'POST':
        of.delete()
        return redirect('production:liste_of')
    return render(request, 'production/confirm_delete.html', {
        'objet': of,
        'titre': f'Supprimer OF {of.numero}',
    })


# ─────────────────────────────────────────────
# Machines
# ─────────────────────────────────────────────

def liste_machines(request):
    machines = Machine.objects.all().order_by('nom')
    return render(request, 'production/liste_machines.html', {'machines': machines})


def ajouter_machine(request):
    if request.method == 'POST':
        form = MachineForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('production:liste_machines')
    else:
        form = MachineForm()
    return render(request, 'production/form_machine.html', {
        'form':  form,
        'titre': 'Ajouter une Machine',
    })


def modifier_machine(request, pk):
    machine = get_object_or_404(Machine, pk=pk)
    if request.method == 'POST':
        form = MachineForm(request.POST, instance=machine)
        if form.is_valid():
            form.save()
            return redirect('production:liste_machines')
    else:
        form = MachineForm(instance=machine)
    return render(request, 'production/form_machine.html', {
        'form':  form,
        'titre': f'Modifier — {machine.nom}',
    })


# ─────────────────────────────────────────────
# Produits
# ─────────────────────────────────────────────

def liste_produits(request):
    produits = Produit.objects.all().order_by('reference')
    return render(request, 'production/liste_produits.html', {'produits': produits})


def ajouter_produit(request):
    if request.method == 'POST':
        form = ProduitForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('production:liste_produits')
    else:
        form = ProduitForm()
    return render(request, 'production/form_produit.html', {
        'form':  form,
        'titre': 'Ajouter un Produit',
    })


def modifier_produit(request, pk):                          # ← ajouté
    produit = get_object_or_404(Produit, pk=pk)
    if request.method == 'POST':
        form = ProduitForm(request.POST, instance=produit)
        if form.is_valid():
            form.save()
            return redirect('production:liste_produits')
    else:
        form = ProduitForm(instance=produit)
    return render(request, 'production/form_produit.html', {
        'form':  form,
        'titre': f'Modifier — {produit.nom}',
    })