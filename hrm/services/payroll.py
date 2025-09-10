import datetime
from django.db.models import Sum
from hrm.models import Employee, SalaryStructure, Attendance, PayrollRun, PayrollAdjustment
from decimal import Decimal

def generate_payroll_for_month(year, month):
    first_day = datetime.date(year, month, 1)
    payrolls_created = 0

    for emp in Employee.objects.filter(is_active=True):
        salary_struct = emp.salary_structures.filter(is_active=True).first()
        if not salary_struct:
            continue

        base_salary = salary_struct.base_salary
        hra = (salary_struct.hra_pct / 100) * base_salary
        gross_salary = base_salary + hra

        # Attendance
        attendance_records = Attendance.objects.filter(
            employee=emp,
            date__year=year,
            date__month=month
        )
        total_days = attendance_records.count()
        absent_days = attendance_records.filter(status='A').count()
        half_days = attendance_records.filter(status='H').count()

        unpaid_deductions = (Decimal(absent_days) + Decimal('0.5') * Decimal(half_days)) * (
                    gross_salary / Decimal(total_days)) if total_days else Decimal('0')

        # Adjustments
        adjustments = PayrollAdjustment.objects.filter(
            payroll__employee=emp,
            payroll__month__year=year,
            payroll__month__month=month
        )
        adjustment_total = adjustments.aggregate(total=Sum('amount'))['total'] or 0

        net_salary = gross_salary - unpaid_deductions + adjustment_total

        # Create or update PayrollRun
        payroll, created = PayrollRun.objects.update_or_create(
            employee=emp,
            month=first_day,
            defaults={
                'gross_salary': gross_salary,
                'deductions': unpaid_deductions,
                'net_salary': net_salary
            }
        )
        if created:
            payrolls_created += 1

    return payrolls_created
