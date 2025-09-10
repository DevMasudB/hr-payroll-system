from django.db import models
from core.models import Company


class Department(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=128)

    class Meta:
        unique_together = ("company", "name")

    def __str__(self):
        return self.name


class Designation(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="designations")
    name = models.CharField(max_length=128)

    class Meta:
        unique_together = ("company", "name")

    def __str__(self):
        return self.name


class Employee(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="employees")
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="employees")
    designation = models.ForeignKey(Designation, on_delete=models.PROTECT, related_name="employees", null=True, blank=True)
    name = models.CharField(max_length=128)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    join_date = models.DateField()
    bank_account = models.CharField(max_length=64, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.email})"


class SalaryStructure(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="salary_structures")
    base_salary = models.DecimalField(max_digits=12, decimal_places=2)
    hra_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # e.g., 20.00 = 20%
    ot_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0)   # per hour
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("employee", "is_active")  # Only one active per employee

    def __str__(self):
        return f"{self.employee.name} - {'Active' if self.is_active else 'Inactive'}"


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('P', 'Present'),
        ('A', 'Absent'),
        ('H', 'Half Day'),
        ('L', 'On Leave'),  # new status
    ]

    employee = models.ForeignKey('Employee', on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='A')

    class Meta:
        unique_together = ('employee', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee} - {self.date} - {self.get_status_display()}"



class LeaveRequest(models.Model):
    LEAVE_TYPE_CHOICES = (
        ("sick", "Sick Leave"),
        ("casual", "Casual Leave"),
        ("annual", "Annual Leave"),
    )
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    )

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leave_requests")
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.name} - {self.leave_type} ({self.status})"


















class PayrollRun(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='payrolls')
    month = models.DateField()
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, editable=False)  # calculated
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0, editable=False)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    status = models.CharField(max_length=20, choices=[('Pending','Pending'),('Paid','Paid')], default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)



class PayrollAdjustment(models.Model):
    TYPE_CHOICES = [
        ('Bonus', 'Bonus'),
        ('Deduction', 'Deduction'),
        ('Tax', 'Tax'),
    ]

    payroll = models.ForeignKey(PayrollRun, on_delete=models.CASCADE, related_name='adjustments')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.TextField(blank=True)

    def __str__(self):
        return f"{self.payroll.employee.name} - {self.type} - {self.amount}"








