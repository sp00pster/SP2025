from django.contrib import admin
from .models import Test, Stimulus, Response, Result

# Register your models here
admin.site.register(Test)
admin.site.register(Stimulus)
admin.site.register(Response)
admin.site.register(Result)