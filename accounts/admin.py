from django.contrib import admin
from django.utils.html import format_html
from .models import Profil


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display  = ('user', 'role_colore', 'department', 'telephone')
    list_filter   = ('role',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'department')

    def role_colore(self, obj):
        couleurs = {
            'ADMIN':       '#ef4444',
            'RESPONSABLE': '#3b82f6',
            'TECHNICIEN':  '#f59e0b',
            'OPERATEUR':   '#94a3b8',
        }
        return format_html('<span style="color:{}; font-weight:600;">{}</span>',
                           couleurs.get(obj.role, '#94a3b8'), obj.get_role_display())
    role_colore.short_description = "Rôle"