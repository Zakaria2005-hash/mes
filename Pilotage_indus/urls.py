from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/',       admin.site.urls),
    path('',  include('production.urls')),
    path('maintenance/', include('maintenance.urls')),
    path('analytics/',   include('analytics.urls',  namespace='analytics')),
    path('accounts/',    include('accounts.urls',   namespace='accounts')),
]
