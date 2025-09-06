from django.contrib import admin

# Register your models here.
from .models import UserRegistrationModel,UserImageMaskModel
admin.site.register(UserRegistrationModel)
admin.site.register(UserImageMaskModel)