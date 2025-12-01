from django.conf import settings
from django.conf.urls import url
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic.base import TemplateView

urlpatterns = [
    path('api/', include('api.urls')),
    path('admin/', admin.site.urls)
]

admin.site.site_header = 'AgroAir Administration'
admin.site.site_title = 'AgroAir Admin Panel'

if settings.DEBUG is True:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)

    try:
        import debug_toolbar

        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass

# Delegate URL resolution to Vue router
urlpatterns += url(r'^.*$',
                   TemplateView.as_view(template_name='home.html'),
                   name='home'),