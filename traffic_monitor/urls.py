from django.urls import path

from . import views


urlpatterns = [
    path('status/', views.health_check),
    path('predict/', views.predict_single),
]

