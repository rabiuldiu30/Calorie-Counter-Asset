from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import CalorieEntryForm, LoginForm, ProfileForm, RegistrationForm
from .models import CalorieEntry, UserProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data["email"]
        user.save()
        login(request, user)
        messages.success(request, "Registration successful. Add your details to calculate your calories.")
        return redirect("dashboard")

    return render(request, "caloryApp/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.cleaned_data["user"])
        return redirect("dashboard")

    return render(request, "caloryApp/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required(login_url="login")
def dashboard_view(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    today = timezone.localdate()
    profile_form = ProfileForm(prefix="profile", instance=profile)
    calorie_form = CalorieEntryForm(prefix="calorie")

    if request.method == "POST":
        if "save_profile" in request.POST:
            profile_form = ProfileForm(request.POST, prefix="profile", instance=profile)
            if profile_form.is_valid():
                saved_profile = profile_form.save(commit=False)
                saved_profile.user = request.user
                saved_profile.save()
                messages.success(request, "Your required calories have been calculated.")
                return redirect("dashboard")

        if "add_calorie" in request.POST:
            calorie_form = CalorieEntryForm(request.POST, prefix="calorie")
            if calorie_form.is_valid():
                calorie_entry = calorie_form.save(commit=False)
                calorie_entry.user = request.user
                calorie_entry.save()
                messages.success(request, "Consumed calories added for today.")
                return redirect("dashboard")

    todays_entries = CalorieEntry.objects.filter(user=request.user, consumed_date=today)
    consumed_today = todays_entries.aggregate(total=Sum("calorie_consumed"))["total"] or 0
    required_calories = float(profile.required_calories) if profile else 0
    remaining_calories = round(required_calories - consumed_today, 2) if profile else 0

    if not profile:
        guideline = "Complete your profile to calculate your daily calorie requirement."
    elif consumed_today < required_calories - 300:
        guideline = "You are below today's target. This may support weight loss if planned safely."
    elif consumed_today > required_calories + 300:
        guideline = "You are above today's target. This may support weight gain if planned safely."
    else:
        guideline = "You are close to today's maintenance calorie target."

    context = {
        "profile": profile,
        "profile_form": profile_form,
        "calorie_form": calorie_form,
        "todays_entries": todays_entries,
        "consumed_today": consumed_today,
        "remaining_calories": remaining_calories,
        "guideline": guideline,
        "today": today,
    }
    return render(request, "caloryApp/dashboard.html", context)
