from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _


class Profil(models.Model):

    ROLE_CHOICES = [
        ('ADMIN',        _('Administrateur')),
        ('RESPONSABLE',  _('Responsable Production')),
        ('TECHNICIEN',   _('Technicien Maintenance')),
        ('OPERATEUR',    _('Opérateur')),
    ]

    user       = models.OneToOneField(User, on_delete=models.CASCADE,
                                      related_name='profil', verbose_name=_("Utilisateur"))
    role       = models.CharField(max_length=20, choices=ROLE_CHOICES,
                                  default='OPERATEUR', verbose_name=_("Rôle"))
    telephone  = models.CharField(max_length=20, blank=True, verbose_name=_("Téléphone"))
    department = models.CharField(max_length=100, blank=True, verbose_name=_("Département"))

    class Meta:
        verbose_name = _("Profil")
        verbose_name_plural = _("Profils")
        ordering = ['user__username']

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.get_role_display()}"

    @property
    def badge_role(self) -> str:
        mapping = {
            'ADMIN':       'badge-red',
            'RESPONSABLE': 'badge-blue',
            'TECHNICIEN':  'badge-orange',
            'OPERATEUR':   'badge-gray',
        }
        return mapping.get(self.role, 'badge-gray')