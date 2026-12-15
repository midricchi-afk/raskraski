"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from store import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('free/<int:pack_id>/', views.subscribe, name='subscribe'),
    path('article/<slug:slug>/', views.article_detail, name='article'),
    path('privacy.html', views.privacy_policy, name='privacy'),
    path('terms.html', views.terms_of_use, name='terms'),
    path('signup/', views.signup, name='signup'),
    path('account/', views.account, name='account'),
    path('download/<int:product_id>/', views.download_product, name='download_product'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('cart/quantity/<int:product_id>/', views.cart_quantity, name='cart_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('reviews/add/', views.submit_review, name='submit_review'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
