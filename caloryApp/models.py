from django.conf import settings
from django.db import models
from django.utils import timezone


class UserProfile(models.Model):
    MALE = "male"
    FEMALE = "female"
    GENDER_CHOICES = [
        (MALE, "Male"),
        (FEMALE, "Female"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    height_cm = models.DecimalField(max_digits=5, decimal_places=2)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    required_calories = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_bmr(self):
        weight = float(self.weight_kg)
        height = float(self.height_cm)

        if self.gender == self.MALE:
            return 66.47 + (13.75 * weight) + (5.003 * height) - (6.755 * self.age)

        return 655.1 + (9.563 * weight) + (1.850 * height) - (4.676 * self.age)

    def save(self, *args, **kwargs):
        self.required_calories = round(self.calculate_bmr(), 2)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.required_calories} kcal"


class CalorieEntry(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=120)
    calorie_consumed = models.PositiveIntegerField()
    consumed_date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-consumed_date", "-created_at"]
        verbose_name_plural = "Calorie entries"

    def __str__(self):
        return f"{self.item_name} - {self.calorie_consumed} kcal"
