from django.db import models
class offer(models.Model):
    candidate_name = models.CharField(max_length=100)
    candidate_email = models.EmailField()
    job_title = models.CharField(max_length=100)
    company_name = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10,decimal_places=2)
    joining_date = models.DateField()
    def __str__(self):
        return self .candidate_name

# Create your models here.
