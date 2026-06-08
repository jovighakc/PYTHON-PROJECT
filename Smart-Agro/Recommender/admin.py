from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Prediction

# Register the custom User model
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('mobile', 'address', 'profile_image')}),
    )

admin.site.register(User, CustomUserAdmin)

# Register the Prediction model to show history in the admin page
@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ('user', 'predicted_crop', 'date', 'N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall')
    list_filter = ('predicted_crop', 'date', 'user')
    search_fields = ('user__username', 'predicted_crop')
    readonly_fields = ('date',)
