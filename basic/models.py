from django.db import models
from django.contrib.auth.models import User

# Create your models here.

# Computed objects cache computations that were already performed
# A computation that has already been performed will not be performed again
class Computed(models.Model):
    input = models.IntegerField()
    output = models.IntegerField()
    time_computed = models.DateTimeField(null=True)

    def __str__(self):
        return(f"{self.input} -> {self.output}")

class Doctor(User): # inherits much from the User class
    def __str__(self): # when called as a string, just print its username
        return f"{self.username}"

class Test(models.Model):
    #link it directly to a Doctor, the CASCADE part means that this will delete if its doctor is deleted
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)

class Score(models.Model):
    #link it directly to a Test, " "
    test = models.ForeignKey(Test, on_delete=models.CASCADE)




