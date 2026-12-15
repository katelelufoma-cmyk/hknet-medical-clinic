from django.contrib import admin
from django.urls import path
from appointments.views import book_appointment, check_status

admin.site.site_header = "KATELE Medical Clinic Administration"
admin.site.site_title = "KATELE Medical Clinic Portal"
admin.site.index_title = "Welcome to KATELE Medical Clinic Staff Dashboard"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', book_appointment, name='book_appointment'),
    path('status/', check_status, name='check_status'),
]