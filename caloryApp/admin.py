from django.contrib import admin

from .models import CalorieEntry, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "gender", "age", "height_cm", "weight_kg", "required_calories")
    search_fields = ("name", "user__username", "user__email")


@admin.register(CalorieEntry)
class CalorieEntryAdmin(admin.ModelAdmin):
    list_display = ("item_name", "user", "calorie_consumed", "consumed_date")
    list_filter = ("consumed_date",)
    search_fields = ("item_name", "user__username", "user__email")

# Register your models here.
