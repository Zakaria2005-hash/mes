

from production.models import OrdreFabrication


def get_charge_machine(of: OrdreFabrication) -> float:
    ofs_actifs = OrdreFabrication.objects.filter(
        machine=of.machine,
        statut__in=['PLANNED', 'IN_PROGRESS']
    ).count()

    charge = min(ofs_actifs / 5.0, 1.0)
    return round(charge, 4)


def get_taux_historique_retard(of: OrdreFabrication) -> float:
    ofs_termines = OrdreFabrication.objects.filter(
        machine=of.machine,
        statut='COMPLETED'
    )
    total = ofs_termines.count()
    if total == 0:
        return 0.3  # ← valeur neutre au lieu de 0

    en_retard = sum(1 for o in ofs_termines if o.est_en_retard)
    return round(en_retard / total, 4)


def get_disponibilite_machine(of: OrdreFabrication) -> float:
    mapping = {
        'DISPO':       1.0,
        'EN_MARCHE':   0.8,
        'MAINTENANCE': 0.3,
        'PANNE':       0.0,
    }
    return mapping.get(of.machine.etat, 0.5)


def get_ratio_quantite(of: OrdreFabrication) -> float:
    if of.machine.capacite_horaire == 0:
        return 1.0
    ratio = of.quantite_prevue / (of.machine.capacite_horaire * 8)
    return round(min(ratio, 1.0), 4)


def extraire_features(of: OrdreFabrication) -> dict:
    return {
        'charge_machine':         get_charge_machine(of),
        'taux_historique_retard': get_taux_historique_retard(of),
        'disponibilite_machine':  get_disponibilite_machine(of),
        'ratio_quantite':         get_ratio_quantite(of),
    }