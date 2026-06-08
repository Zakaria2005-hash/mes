"""
Service Layer — Analytics
Toute la logique métier ML est centralisée ici.
Les vues ne contiennent aucune logique ML.
"""

import logging
from typing import List, Optional

from production.models import OrdreFabrication
from .models import PredictionRetard, AlerteProduction
from .ml.features import extraire_features
from .ml.model import predire_retard

logger = logging.getLogger(__name__)

SEUIL_CRITIQUE: float = 75.0
SEUIL_ELEVE:    float = 50.0
SEUIL_MOYEN:    float = 25.0


def determiner_niveau_risque(probabilite: float) -> str:
    if probabilite >= SEUIL_CRITIQUE:
        return PredictionRetard.NIVEAU_CRITIQUE
    if probabilite >= SEUIL_ELEVE:
        return PredictionRetard.NIVEAU_ELEVE
    if probabilite >= SEUIL_MOYEN:
        return PredictionRetard.NIVEAU_MOYEN
    return PredictionRetard.NIVEAU_FAIBLE


def predire_et_sauvegarder(of: OrdreFabrication) -> Optional[PredictionRetard]:

    try:
        features = extraire_features(of)
        resultat = predire_retard(features)
        probabilite = float(resultat.get('probabilite', 0.0))
        probabilite = round(min(max(probabilite, 0.0), 100.0), 2)
        niveau = determiner_niveau_risque(probabilite)

        prediction, created = PredictionRetard.objects.update_or_create(
            ordre_fabrication=of,
            defaults={
                'probabilite_retard':       probabilite,
                'niveau_risque':            niveau,
                'charge_machine':           features.get('charge_machine', 0.0),
                'taux_historique_retard':   features.get('taux_historique_retard', 0.0),
                'disponibilite_machine':    features.get('disponibilite_machine', 0.0),
                'ratio_quantite':           features.get('ratio_quantite', 0.0),
                'features_json':            features,
            }
        )

        if probabilite >= SEUIL_CRITIQUE:
            AlerteProduction.objects.create(
                ordre_fabrication=of,
                message=(
                    f"OF {of.numero} : risque critique détecté "
                    f"({probabilite:.1f}%) — Machine : {of.machine.nom}"
                ),
                gravite=AlerteProduction.GRAVITE_CRITICAL,
                est_resolue=False,
            )
            logger.warning(f"Alerte CRITIQUE générée pour OF {of.numero} ({probabilite:.1f}%)")

        logger.info(f"Prédiction {'créée' if created else 'mise à jour'} : OF {of.numero} → {probabilite:.1f}%")
        return prediction

    except Exception as e:
        logger.error(f"Erreur prédiction OF {of.numero} : {e}", exc_info=True)
        return None


def predire_tous_ofs_actifs() -> List[PredictionRetard]:
    ofs_actifs = OrdreFabrication.objects.filter(
        statut__in=['PLANNED', 'IN_PROGRESS']
    ).select_related('produit', 'machine')

    predictions = []
    for of in ofs_actifs:
        p = predire_et_sauvegarder(of)
        if p:
            predictions.append(p)
    return predictions

