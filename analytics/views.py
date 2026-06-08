"""
Vues Analytics — Dashboard de suivi en temps réel.
"""

import json
from datetime import timedelta

from django.shortcuts import render
from django.db.models import Avg
from django.utils import timezone

from .models import PredictionRetard, AlerteProduction
from .services import predire_tous_ofs_actifs
from production.models import OrdreFabrication, Machine


def dashboard_analytics(request):
    """Dashboard Analytics complet."""

    # ── Mise à jour des prédictions ─────────────────────────
    predire_tous_ofs_actifs()

    today = timezone.now().date()

    # ── KPIs ML ─────────────────────────────────────────────
    risque_moyen_jour = round(
        PredictionRetard.objects
        .filter(date_prediction__date=today)
        .aggregate(moy=Avg('probabilite_retard'))['moy'] or 0.0,
        1
    )

    alertes_non_resolues = AlerteProduction.objects.filter(est_resolue=False).count()
    alertes_critiques    = AlerteProduction.objects.filter(
        est_resolue=False,
        gravite=AlerteProduction.GRAVITE_CRITICAL
    ).count()

    total_predictions_jour = PredictionRetard.objects.filter(
        date_prediction__date=today
    ).count()

    risque_critique = PredictionRetard.objects.filter(niveau_risque='CRITIQUE').count()
    risque_eleve    = PredictionRetard.objects.filter(niveau_risque='ELEVE').count()
    risque_moyen    = PredictionRetard.objects.filter(niveau_risque='MOYEN').count()
    risque_faible   = PredictionRetard.objects.filter(niveau_risque='FAIBLE').count()

    # ── Stats production ────────────────────────────────────
    total_ofs         = OrdreFabrication.objects.count()
    ofs_en_cours      = OrdreFabrication.objects.filter(statut='IN_PROGRESS').count()
    ofs_termines      = OrdreFabrication.objects.filter(statut='COMPLETED').count()
    machines_en_panne = Machine.objects.filter(etat='PANNE').count()

    # ── Tableaux ────────────────────────────────────────────
    top_5_risque = (
        PredictionRetard.objects
        .select_related('ordre_fabrication__produit', 'ordre_fabrication__machine')
        .filter(ordre_fabrication__statut__in=['PLANNED', 'IN_PROGRESS'])
        .order_by('-probabilite_retard')[:5]
    )

    toutes_predictions = (
        PredictionRetard.objects
        .select_related('ordre_fabrication__produit', 'ordre_fabrication__machine')
        .order_by('-probabilite_retard')
    )

    dernieres_alertes = (
        AlerteProduction.objects
        .select_related('ordre_fabrication')
        .filter(est_resolue=False)
        .order_by('-date_creation')[:10]
    )

    # ── Graphique 1 : Évolution 7 jours ─────────────────────
    evolution_7j = []
    for i in range(6, -1, -1):
        date_j = today - timedelta(days=i)
        moy = (
            PredictionRetard.objects
            .filter(date_prediction__date=date_j)
            .aggregate(moy=Avg('probabilite_retard'))['moy'] or 0.0
        )
        evolution_7j.append({
            'date':   date_j.strftime('%d/%m'),
            'valeur': round(moy, 1)
        })

    # ── Graphique 2 : Distribution ──────────────────────────
    dist_risque = {
        'labels': ['Faible', 'Moyen', 'Élevé', 'Critique'],
        'data':   [risque_faible, risque_moyen, risque_eleve, risque_critique],
        'colors': ['#10b981', '#f59e0b', '#ef4444', '#7f1d1d'],
    }

    # ── Graphique 3 : Par machine ────────────────────────────
    par_machine = list(
        PredictionRetard.objects
        .values('ordre_fabrication__machine__nom')
        .annotate(risque_moy=Avg('probabilite_retard'))
        .order_by('-risque_moy')[:8]
    )

    context = {
        # KPIs ML
        'risque_moyen_jour':      risque_moyen_jour,
        'alertes_non_resolues':   alertes_non_resolues,
        'alertes_critiques':      alertes_critiques,
        'total_predictions_jour': total_predictions_jour,
        'risque_critique':        risque_critique,
        'risque_eleve':           risque_eleve,
        'risque_moyen':           risque_moyen,
        'risque_faible':          risque_faible,

        # KPIs Production
        'total_ofs':              total_ofs,
        'ofs_en_cours':           ofs_en_cours,
        'ofs_termines':           ofs_termines,
        'machines_en_panne':      machines_en_panne,

        # Tableaux
        'top_5_risque':           top_5_risque,
        'toutes_predictions':     toutes_predictions,
        'dernieres_alertes':      dernieres_alertes,

        # JSON Chart.js
        'json_evolution_7j':  json.dumps({
            'labels': [e['date'] for e in evolution_7j],
            'data':   [e['valeur'] for e in evolution_7j],
        }),
        'json_dist_risque': json.dumps(dist_risque),
        'json_risque_machines': json.dumps({
            'labels': [r['ordre_fabrication__machine__nom'] for r in par_machine],
            'data':   [round(r['risque_moy'], 1) for r in par_machine],
        }),
    }

    return render(request, 'analytics/dashboard.html', context)
