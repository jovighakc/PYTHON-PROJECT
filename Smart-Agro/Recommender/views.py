from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from .forms import CustomUserCreationForm
from .models import User, Prediction
import pickle
import os
import numpy as np

import urllib.parse

# Load the ML model
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'crop_predictor.pkl')
with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def predict_crop(request):
    if request.method == 'POST':
        try:
            n = float(request.POST.get('n'))
            p = float(request.POST.get('p'))
            k = float(request.POST.get('k'))
            temp = float(request.POST.get('temp'))
            hum = float(request.POST.get('hum'))
            ph = float(request.POST.get('ph'))
            rain = float(request.POST.get('rain'))

            input_data = np.array([[n, p, k, temp, hum, ph, rain]])
            prediction = model.predict(input_data)[0]

            # Save prediction to DB
            Prediction.objects.create(
                user=request.user,
                N=n, P=p, K=k,
                temperature=temp,
                humidity=hum,
                ph=ph,
                rainfall=rain,
                predicted_crop=prediction
            )

            # Generate a perfectly matching HD image using Pollinations AI
            crop_name = str(prediction).lower().strip()
            prompt = f"beautiful vibrant farm growing {crop_name} plant crop, high quality photography, outdoors, 8k"
            prompt_encoded = urllib.parse.quote(prompt)
            crop_image_url = f"https://image.pollinations.ai/prompt/{prompt_encoded}?width=1920&height=1080&nologo=true"

            return render(request, 'result.html', {'prediction': prediction, 'crop_image_url': crop_image_url})
        except Exception as e:
            messages.error(request, f"Error in prediction: {str(e)}")
            return redirect('predict_crop')
    
    return render(request, 'predict.html')

@login_required
def history(request):
    predictions = Prediction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'history.html', {'predictions': predictions})

@login_required
def delete_prediction(request, pk):
    prediction = get_object_or_404(Prediction, pk=pk, user=request.user)
    prediction.delete()
    messages.success(request, "Prediction record deleted.")
    return redirect('history')

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password updated successfully!")
            return redirect('home')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'registration/change_password.html', {'form': form})

from django.utils import timezone

# Admin Module Views
def is_admin(user):
    return user.is_superuser

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    today = timezone.now().date()
    
    total_users = User.objects.filter(is_superuser=False).count()
    total_predictions = Prediction.objects.count()
    
    # Calculate metrics for today
    predictions_today = Prediction.objects.filter(date__date=today).count()
    users_today = User.objects.filter(date_joined__date=today, is_superuser=False).count()
    
    recent_predictions = Prediction.objects.all().order_by('-date')[:10]
    
    context = {
        'total_users': total_users,
        'total_predictions': total_predictions,
        'predictions_today': predictions_today,
        'users_today': users_today,
        'recent_predictions': recent_predictions
    }
    return render(request, 'admin/dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def manage_users(request):
    users = User.objects.all().exclude(is_superuser=True)
    return render(request, 'admin/users.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def delete_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('manage_users')
