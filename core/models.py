from django.db import models

# Create your models here.

from django.db import models

class Company(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    timezone = models.CharField(max_length=64, default="Asia/Dhaka")

    def __str__(self):
        return self.name

