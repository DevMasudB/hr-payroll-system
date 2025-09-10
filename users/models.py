from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models

class UserAccount(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("hr", "HR"),
        ("employee", "Employee"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="employee")
    company = models.ForeignKey("core.Company", null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.username} ({self.role})"

