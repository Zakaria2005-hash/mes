from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from production.models import OrdreFabrication


class PredictionRetard(models.Model):
    """
    Stocke le résultat de chaque prédiction ML pour un OF donné.
    OneToOne garantit une seule prédiction active par OF.
    """

    NIVEAU_RISQUE_CHOICES = [
        ('FAIBLE',   _('Faible')),
        ('MOYEN',    _('Moyen')),
        ('ELEVE',    _('Élevé')),
        ('CRITIQUE', _('Critique')),
    ]

    NIVEAU_FAIBLE   = 'FAIBLE'
    NIVEAU_MOYEN    = 'MOYEN'
    NIVEAU_ELEVE    = 'ELEVE'
    NIVEAU_CRITIQUE = 'CRITIQUE'

    ordre_fabrication = models.OneToOneField(
        OrdreFabrication,
        on_delete=models.CASCADE,
        related_name='prediction_retard',
        verbose_name=_("Ordre de Fabrication")
    )
    probabilite_retard = models.FloatField(
        verbose_name=_("Probabilité de retard (0-100)"),
        help_text=_("Valeur entre 0 et 100 générée par le modèle ML.")
    )
    niveau_risque = models.CharField(
        max_length=20,
        choices=NIVEAU_RISQUE_CHOICES,
        default='FAIBLE',
        verbose_name=_("Niveau de risque")
    )
    # Stockage des 4 features pour traçabilité complète
    charge_machine          = models.FloatField(default=0.0, verbose_name=_("Charge machine"))
    taux_historique_retard  = models.FloatField(default=0.0, verbose_name=_("Taux historique retard"))
    disponibilite_machine   = models.FloatField(default=0.0, verbose_name=_("Disponibilité machine"))
    ratio_quantite          = models.FloatField(default=0.0, verbose_name=_("Ratio quantité"))
    features_json = models.JSONField(
        verbose_name=_("Features d'entrée"),
        help_text=_("Dictionnaire complet des variables utilisées."),
        default=dict
    )
    date_prediction = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Date de prédiction")
    )

    class Meta:
        verbose_name = _("Prédiction de Retard")
        verbose_name_plural = _("Prédictions de Retard")
        ordering = ['-date_prediction']
        indexes = [
            models.Index(fields=['-date_prediction']),
            models.Index(fields=['probabilite_retard']),
            models.Index(fields=['niveau_risque']),
        ]

    def __str__(self) -> str:
        return (
            f"Prédiction OF {self.ordre_fabrication.numero} "
            f"— {self.probabilite_retard:.1f}% ({self.get_niveau_risque_display()})"
        )

    @property
    def badge_css(self) -> str:
        mapping = {
            self.NIVEAU_CRITIQUE: 'badge-danger',
            self.NIVEAU_ELEVE:    'badge-warning',
            self.NIVEAU_MOYEN:    'badge-primary',
            self.NIVEAU_FAIBLE:   'badge-success',
        }
        return mapping.get(self.niveau_risque, 'badge-gray')


class AlerteProduction(models.Model):
    """
    Alerte générée automatiquement par le moteur ML
    quand la probabilité dépasse un seuil critique.
    """

    GRAVITE_CHOICES = [
        ('LOW',      _('Faible')),
        ('MEDIUM',   _('Moyenne')),
        ('CRITICAL', _('Critique')),
    ]

    GRAVITE_LOW      = 'LOW'
    GRAVITE_MEDIUM   = 'MEDIUM'
    GRAVITE_CRITICAL = 'CRITICAL'

    ordre_fabrication = models.ForeignKey(
        OrdreFabrication,
        on_delete=models.CASCADE,
        related_name='alertes',
        verbose_name=_("Ordre de Fabrication"),
        null=True,
        blank=True
    )
    message = models.CharField(max_length=255, verbose_name=_("Message"))
    gravite = models.CharField(
        max_length=10,
        choices=GRAVITE_CHOICES,
        default='MEDIUM',
        verbose_name=_("Gravité")
    )
    est_resolue = models.BooleanField(default=False, verbose_name=_("Résolue"))
    date_creation = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Date de création")
    )

    class Meta:
        verbose_name = _("Alerte de Production")
        verbose_name_plural = _("Alertes de Production")
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['est_resolue', '-date_creation']),
            models.Index(fields=['gravite']),
        ]

    def __str__(self) -> str:
        return f"[{self.get_gravite_display()}] {self.message}"

    @property
    def badge_css(self) -> str:
        mapping = {
            self.GRAVITE_LOW:      'badge-success',
            self.GRAVITE_MEDIUM:   'badge-warning',
            self.GRAVITE_CRITICAL: 'badge-danger',
        }
        return mapping.get(self.gravite, 'badge-gray')
