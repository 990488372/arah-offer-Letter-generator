"""
URL configuration for offerletter project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.urls import path
from offers import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home, name='home'),
    path('create-offer/', views.create_offer, name='create_offer'),
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('offer-preview/<int:candidate_id>/', views.offer_preview, name='offer_preview'),
    path('download-pdf/<int:candidate_id>/', views.download_offer_pdf, name='download_offer_pdf'),
]
