

import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction

from production.models import OrdreFabrication

logger = logging.getLogger(__name__)

STATUTS_ACTIFS = {'PLANNED', 'IN_PROGRESS'}


@receiver(post_save, sender=OrdreFabrication)
def trigger_prediction(sender, instance: OrdreFabrication, **kwargs) -> None:
    if instance.statut not in STATUTS_ACTIFS:
        return

    of_id: int = instance.pk

    def _run() -> None:
        try:
            from analytics.services import predire_et_sauvegarder
            pred = predire_et_sauvegarder(instance)
            if pred:
                logger.info(f"Signal : prédiction OF {of_id} → {pred.probabilite_retard:.1f}%")
        except Exception as e:
            logger.error(f"Signal : erreur OF {of_id} : {e}", exc_info=True)

    transaction.on_commit(_run)