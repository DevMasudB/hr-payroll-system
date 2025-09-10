from django.contrib import admin
from .models import Department,  Designation, Employee, SalaryStructure, Attendance, LeaveRequest, PayrollRun, PayrollAdjustment
import datetime
from django.shortcuts import render, redirect

from django.contrib import admin, messages
from hrm.models import PayrollRun
from hrm.services.payroll import generate_payroll_for_month

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "company")
    list_filter = ("company",)
    search_fields = ("name",)


@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "company")
    list_filter = ("company",)
    search_fields = ("name",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "company", "department", "designation")
    list_filter = ("company", "department", "is_active")
    search_fields = ("name", "email", "phone")
    ordering = ("id",)


@admin.register(SalaryStructure)
class SalaryStructureAdmin(admin.ModelAdmin):
    list_display = ("employee_id_display", "employee", "base_salary", "hra_pct", "ot_rate", "is_active", "created_at")
    list_filter = ("is_active", "employee__company")
    search_fields = ("employee__name", "employee__email")

    def employee_id_display(self, obj):
        return obj.employee.id

    employee_id_display.short_description = "Employee ID"
    ordering = ("id",)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("employee_id_display", "employee", "designation_display", "date", "status")
    list_filter = ("date", "status", "employee__department")
    ordering = ("-date",)

    # Show Employee ID
    def employee_id_display(self, obj):
        return obj.employee.id

    employee_id_display.short_description = "Employee ID"

    # Show Designation
    def designation_display(self, obj):
        return obj.employee.designation

    designation_display.short_description = "Designation"

    def add_view(self, request, form_url="", extra_context=None):
        """Bulk Attendance Add Page: all employees in one table"""
        employees = Employee.objects.filter(is_active=True).order_by("name")

        if request.method == "POST":
            date = request.POST.get("date")
            if date:
                for emp in employees:
                    status = request.POST.get(f"status_{emp.id}", "A")
                    Attendance.objects.update_or_create(
                        employee=emp,
                        date=date,
                        defaults={"status": status},
                    )
                self.message_user(request, f"Attendance saved for {date}.")
                return redirect("../")  # back to Attendance list

        context = {
            "employees": employees,
            "title": "Add Attendance",
            "statuses": Attendance.STATUS_CHOICES,
            "today": datetime.date.today(),
        }
        return render(request, "admin/hrm/add_attendance.html", context)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ("employee", "leave_type", "start_date", "end_date", "status")
    list_filter = ("status", "leave_type", "employee__company")
    search_fields = ("employee__name", "employee__email")




@admin.register(PayrollRun)
class PayrollRunAdmin(admin.ModelAdmin):
    list_display = ("id", "employee", "month", "gross_salary", "deductions", "net_salary", "status")

    def add_view(self, request, form_url="", extra_context=None):
        if request.method == "POST":
            year = int(request.POST.get("year"))
            month = int(request.POST.get("month"))
            created_count = generate_payroll_for_month(year, month)
            self.message_user(request, f"Payroll generated for {created_count} employees.", level=messages.SUCCESS)
            return redirect("../")

        today = datetime.date.today()
        context = {
            "title": "Generate Payroll",
            "today": today,
        }
        return render(request, "admin/hrm/generate_payroll.html", context)



@admin.register(PayrollAdjustment)
class PayrollAdjustmentAdmin(admin.ModelAdmin):
    list_display = ("payroll", "type", "amount", "reason")
    list_filter = ("type",)
    search_fields = ("payroll__employee__name",)
