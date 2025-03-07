from django.contrib import admin

from .models import *

# Register your models here.


admin.site.register(Doctor)
admin.site.register(Notification)
admin.site.register(Patient)
admin.site.register(Test)
admin.site.register(Stimulus)
admin.site.register(Response)
admin.site.register(Result)
admin.site.register(Configuration)
