from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from production.models import Machine


class Panne(models.Model):
    CAUSE_CHOICES = [
        ('MECANIQUE',   _('Mécanique')),
        ('ELECTRIQUE',  _('Électrique')),
        ('HYDRAULIQUE', _('Hydraulique')),
        ('PNEUMATIQUE', _('Pneumatique')),
        ('LOGICIEL',    _('Logiciel')),
        ('AUTRE',       _('Autre')),
    ]
    CAUSE_BADGES = {
        'MECANIQUE':   'badge-warning',
        'ELECTRIQUE':  'badge-danger',
        'HYDRAULIQUE': 'badge-primary',
        'PNEUMATIQUE': 'badge-gray',
        'LOGICIEL':    'badge-primary',
        'AUTRE':       'badge-gray',
    }

    machine           = models.ForeignKey(Machine, on_delete=models.PROTECT,
                                          related_name='pannes', verbose_name=_("Machine"))
    date_debut        = models.DateTimeField(verbose_name=_("Début de panne"))
    date_fin          = models.DateTimeField(null=True, blank=True, verbose_name=_("Fin de panne"))
    cause             = models.CharField(max_length=20, choices=CAUSE_CHOICES,
                                         default='AUTRE', verbose_name=_("Cause"))
    description       = models.TextField(verbose_name=_("Description"))
    action_corrective = models.TextField(blank=True, verbose_name=_("Action corrective"))
    resolue           = models.BooleanField(default=False, verbose_name=_("Résolue"))

    class Meta:
        verbose_name = _("Panne")
        verbose_name_plural = _("Pannes")
        ordering = ['-date_debut']
        indexes = [
            models.Index(fields=['machine', '-date_debut']),
            models.Index(fields=['resolue']),
        ]

    def __str__(self):
        return f"Panne {self.machine.nom} — {self.date_debut:%d/%m/%Y %H:%M}"

    @property
    def duree_minutes(self) -> float:
        fin = self.date_fin or timezone.now()
        return round((fin - self.date_debut).total_seconds() / 60, 1)

    @property
    def badge_cause(self) -> str:
        return self.CAUSE_BADGES.get(self.cause, 'badge-gray')

    @property
    def badge_statut(self) -> str:
        return 'badge-success' if self.resolue else 'badge-danger'


class PlanMaintenance(models.Model):
    PERIODICITE_CHOICES = [
        ('QUOTIDIEN',   _('Quotidien')),
        ('HEBDO',       _('Hebdomadaire')),
        ('MENSUEL',     _('Mensuel')),
        ('TRIMESTRIEL', _('Trimestriel')),
        ('ANNUEL',      _('Annuel')),
    ]
    STATUT_CHOICES = [
        ('PLANIFIE', _('Planifié')),
        ('EN_COURS', _('En cours')),
        ('REALISE',  _('Réalisé')),
        ('REPORTE',  _('Reporté')),
    ]
    STATUT_BADGES = {
        'PLANIFIE': 'badge-primary',
        'EN_COURS': 'badge-warning',
        'REALISE':  'badge-success',
        'REPORTE':  'badge-gray',
    }

    machine        = models.ForeignKey(Machine, on_delete=models.PROTECT,
                                       related_name='plans_maintenance', verbose_name=_("Machine"))
    titre          = models.CharField(max_length=100, verbose_name=_("Titre de l'intervention"))
    description    = models.TextField(blank=True, verbose_name=_("Description"))
    periodicite    = models.CharField(max_length=20, choices=PERIODICITE_CHOICES,
                                      default='MENSUEL', verbose_name=_("Périodicité"))
    date_prevue    = models.DateField(verbose_name=_("Date prévue"))
    date_realisee  = models.DateField(null=True, blank=True, verbose_name=_("Date réalisée"))
    statut         = models.CharField(max_length=20, choices=STATUT_CHOICES,
                                      default='PLANIFIE', verbose_name=_("Statut"))
    technicien     = models.CharField(max_length=100, blank=True, verbose_name=_("Technicien"))
    duree_prevue_h = models.FloatField(default=1.0, validators=[MinValueValidator(0.0)],
                                       verbose_name=_("Durée prévue (h)"))

    class Meta:
        verbose_name = _("Plan de Maintenance")
        verbose_name_plural = _("Plans de Maintenance")
        ordering = ['date_prevue']
        indexes = [
            models.Index(fields=['machine', 'statut']),
            models.Index(fields=['date_prevue']),
        ]

    def __str__(self):
        return f"{self.titre} — {self.machine.nom} ({self.date_prevue})"

    @property
    def est_en_retard(self) -> bool:
        if self.statut == 'REALISE':
            return False
        return self.date_prevue < timezone.now().date()

    @property
    def badge_statut(self) -> str:
        return self.STATUT_BADGES.get(self.statut, 'badge-gray')