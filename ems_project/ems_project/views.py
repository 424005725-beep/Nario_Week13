from django.http import JsonResponse, HttpResponse
from employees.models import Employee


def home_view(request):
    return HttpResponse("Employee Management System Backend is running. Visit /admin or /employees/1/")


def employee_detail_view(request, emp_id: int):
    emp = Employee.objects.filter(pk=emp_id).first()
    if not emp:
        return JsonResponse({"error": "Employee not found"}, status=404)
    return JsonResponse({
        "id": emp.id,
        "name": emp.name,
        "position": emp.position,
        "department": emp.department,
        "date_hired": emp.date_hired.isoformat(),
    })