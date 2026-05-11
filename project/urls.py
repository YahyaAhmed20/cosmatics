from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import set_language
from django.contrib.sitemaps.views import sitemap
from .sitemaps import StaticViewSitemap  # استيراد الـ sitemap
from home.views import robots_txt
from django.shortcuts import redirect
from services import views as service_views


urlpatterns = [
    path('admin/', admin.site.urls),


    # المصادقة عبر allauth و Django auth
    path('accounts/', include('allauth.urls')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('i18n/setlang/', set_language, name='set_language'),

    

    # باقي التطبيقات
    path('about/', include('about.urls', namespace='about')),
    path('services/', include('services.urls', namespace='services')),
    path('contact-us/', include('contact.urls', namespace='contact')),
    path('', include('home.urls', namespace='home')),
    

    
    path('sitemap.xml', sitemap, {'sitemaps': {'static': StaticViewSitemap}}, name='django.contrib.sitemaps.views.sitemap'),
    # Robots.txt
    path('robots.txt', robots_txt, name='robots'),
    path(
    'payment/result/',
    service_views.payment_result
),
    
]

# إعدادات الملفات الثابتة (في وضع التطوير)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
