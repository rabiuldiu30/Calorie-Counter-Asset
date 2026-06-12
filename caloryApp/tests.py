from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import CalorieEntry, UserProfile


class CalorieCounterTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="StrongPass123",
        )

    def test_profile_calculates_male_bmr(self):
        profile = UserProfile.objects.create(
            user=self.user,
            name="Student",
            age=25,
            gender=UserProfile.MALE,
            height_cm=170,
            weight_kg=70,
        )

        self.assertAlmostEqual(float(profile.required_calories), 1710.61, places=2)

    def test_dashboard_saves_profile_and_calorie_entry(self):
        self.client.login(username="student", password="StrongPass123")

        profile_response = self.client.post(
            reverse("dashboard"),
            {
                "save_profile": "1",
                "profile-name": "Student",
                "profile-age": "25",
                "profile-gender": UserProfile.FEMALE,
                "profile-height_cm": "160",
                "profile-weight_kg": "55",
            },
        )
        self.assertRedirects(profile_response, reverse("dashboard"))
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())

        calorie_response = self.client.post(
            reverse("dashboard"),
            {
                "add_calorie": "1",
                "calorie-item_name": "Rice",
                "calorie-calorie_consumed": "250",
            },
        )
        self.assertRedirects(calorie_response, reverse("dashboard"))
        self.assertEqual(CalorieEntry.objects.filter(user=self.user).count(), 1)

        dashboard_response = self.client.get(reverse("dashboard"))
        self.assertContains(dashboard_response, "250")

# Create your tests here.
