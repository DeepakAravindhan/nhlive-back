from django.urls import path
from . import views

urlpatterns = [
    # ... other URLs ...
    path('contact-submit/', views.contact_form_submit, name='contact_submit'),
]