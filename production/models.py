from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class Produit(models.Model):
    reference = models.CharField(max_length=50, unique=True, verbose_name=_("Référence"))
    nom = models.CharField(max_length=100, verbose_name=_("Nom du produit"))
    temps_cycle_standard = models.FloatField(
        verbose_name=_("Temps cycle standard (s)"),
        validators=[MinValueValidator(0.0)]
    )

    class Meta:
        verbose_name = _("Produit")
        verbose_name_plural = _("Produits")
        ordering = ['nom']
        indexes = [
            models.Index(fields=['reference']),
        ]

    def __str__(self):
        return f"{self.reference} — {self.nom}"


class Machine(models.Model):

    ETAT_CHOICES = [  # type: ignore[var-annotated]
        ('DISPO',       _('Disponible')),
        ('EN_MARCHE',   _('En marche')),
        ('PANNE',       _('En panne')),
        ('MAINTENANCE', _('Maintenance')),
    ]

    nom = models.CharField(max_length=50, verbose_name=_("Nom"))
    code = models.CharField(max_length=20, unique=True, verbose_name=_("Code"))
    capacite_horaire = models.IntegerField(
        verbose_name=_("Capacité horaire (unités/h)"),
        validators=[MinValueValidator(0)]
    )
    etat = models.CharField(
        max_length=20,
        choices=ETAT_CHOICES,
        default='DISPO',
        verbose_name=_("État")
    )

    class Meta:
        verbose_name = _("Machine")
        verbose_name_plural = _("Machines")
        ordering = ['nom']
        indexes = [
            models.Index(fields=['etat']),
            models.Index(fields=['code']),
        ]

    def __str__(self):
        return f"{self.nom} ({self.code})"


class OrdreFabrication(models.Model):

    STATUT_CHOICES = [  # type: ignore[var-annotated]
        ('PENDING',     _('En attente')),
        ('PLANNED',     _('Planifié')),
        ('IN_PROGRESS', _('En cours')),
        ('ON_HOLD',     _('Suspendu')),
        ('COMPLETED',   _('Terminé')),
        ('CANCELLED',   _('Annulé')),
    ]

    STATUT_BADGES = {
        'PENDING':     'badge-gray',
        'PLANNED':     'badge-blue',
        'IN_PROGRESS': 'badge-blue',
        'ON_HOLD':     'badge-orange',
        'COMPLETED':   'badge-green',
        'CANCELLED':   'badge-red',
    }

    numero = models.CharField(max_length=20, unique=True, verbose_name=_("N° OF"))

    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
        related_name='ordres_fabrication',
        verbose_name=_("Produit")
    )
    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
        related_name='ordres_fabrication',
        verbose_name=_("Machine")
    )

    quantite_prevue = models.IntegerField(
        verbose_name=_("Qté prévue"),
        validators=[MinValueValidator(1)]
    )
    quantite_produite = models.IntegerField(
        default=0,
        verbose_name=_("Qté produite"),
        validators=[MinValueValidator(0)]
    )
    quantite_rebut = models.IntegerField(
        default=0,
        verbose_name=_("Qté rebut"),
        validators=[MinValueValidator(0)]
    )

    date_debut = models.DateTimeField(verbose_name=_("Date de début"))
    date_fin_prevue = models.DateTimeField(null=True, blank=True, verbose_name=_("Date fin prévue"))
    date_fin_reelle = models.DateTimeField(null=True, blank=True, verbose_name=_("Date fin réelle"))

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='PENDING',
        verbose_name=_("Statut")
    )

    class Meta:
        verbose_name = _("Ordre de Fabrication")
        verbose_name_plural = _("Ordres de Fabrication")
        ordering = ['-date_debut']
        indexes = [
            models.Index(fields=['statut', '-date_debut']),
            models.Index(fields=['machine', 'statut']),
            models.Index(fields=['numero']),
        ]

    def __str__(self):
        return self.numero

    def clean(self):
        errors = {}

        if self.quantite_produite is not None and self.quantite_prevue is not None:
            if self.quantite_produite > self.quantite_prevue:
                errors['quantite_produite'] = _(
                    "La quantité produite (%(produite)s) ne peut pas dépasser "
                    "la quantité prévue (%(prevue)s)."
                ) % {
                    'produite': self.quantite_produite,
                    'prevue':   self.quantite_prevue,
                }

        if self.date_debut:
            if self.date_fin_prevue and self.date_fin_prevue <= self.date_debut:
                errors['date_fin_prevue'] = _(
                    "La date de fin prévue doit être postérieure à la date de début."
                )
            if self.date_fin_reelle and self.date_fin_reelle <= self.date_debut:
                errors['date_fin_reelle'] = _(
                    "La date de fin réelle doit être postérieure à la date de début."
                )

        if errors:
            raise ValidationError(errors)

    @property
    def rendement(self) -> float:
        if not self.quantite_prevue:
            return 0.0
        return self.quantite_produite / self.quantite_prevue

    @property
    def qualite(self) -> float:
        total = (self.quantite_produite or 0) + (self.quantite_rebut or 0)
        if not total:
            return 0.0
        return (self.quantite_produite or 0) / total

    @property
    def rendement_pct(self) -> float:
        return min(round(self.rendement * 100, 1), 100.0)

    @property
    def qualite_pct(self) -> float:
        return min(round(self.qualite * 100, 1), 100.0)

    @property
    def est_en_retard(self) -> bool:
        if not self.date_fin_prevue:
            return False
        if self.date_fin_reelle:
            return self.date_fin_reelle > self.date_fin_prevue
        return timezone.now() > self.date_fin_prevue

    @property
    def badge_statut(self) -> str:
        return self.STATUT_BADGES.get(self.statut, 'badge-gray')


class ProductionRecord(models.Model):
    ordre_fabrication = models.ForeignKey(
        OrdreFabrication,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name=_("Ordre de Fabrication")
    )
    timestamp = models.DateTimeField(
        verbose_name=_("Horodatage"),
        default=timezone.now
    )
    quantite_produite = models.IntegerField(
        verbose_name=_("Qté produite"),
        validators=[MinValueValidator(0)]
    )
    quantite_rebut = models.IntegerField(
        default=0,
        verbose_name=_("Qté rebut"),
        validators=[MinValueValidator(0)]
    )
    temps_cycle_reel = models.FloatField(
        verbose_name=_("Temps cycle réel (s)"),
        validators=[MinValueValidator(0.0)]
    )

    class Meta:
        verbose_name = _("Enregistrement de Production")
        verbose_name_plural = _("Enregistrements de Production")
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['ordre_fabrication', '-timestamp']),
        ]

    def __str__(self):
        return f"Record OF {self.ordre_fabrication.numero} — {self.timestamp:%d/%m/%Y %H:%M}"



