from django.contrib import admin
from django.urls import path
from .views import home_view, employee_detail_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home_view, name="home"),
    path("employees/<int:emp_id>/", employee_detail_view, name="employee_detail"),
]