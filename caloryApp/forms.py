from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import CalorieEntry, UserProfile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class LoginForm(forms.Form):
    username_or_email = forms.CharField(label="Username or email")
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        username_or_email = cleaned_data.get("username_or_email")
        password = cleaned_data.get("password")

        if username_or_email and password:
            username = username_or_email
            user_by_email = User.objects.filter(email__iexact=username_or_email).first()
            if user_by_email:
                username = user_by_email.username

            user = authenticate(username=username, password=password)
            if user is None:
                raise forms.ValidationError("Invalid username/email or password.")
            cleaned_data["user"] = user

        return cleaned_data


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["name", "age", "gender", "height_cm", "weight_kg"]
        labels = {
            "height_cm": "Height (cm)",
            "weight_kg": "Weight (kg)",
        }


class CalorieEntryForm(forms.ModelForm):
    class Meta:
        model = CalorieEntry
        fields = ["item_name", "calorie_consumed"]
        labels = {
            "item_name": "Item name",
            "calorie_consumed": "Calories consumed",
        }
