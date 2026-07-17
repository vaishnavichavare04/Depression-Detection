import numpy as np
import os
from django.shortcuts import render,redirect
from django.shortcuts import get_object_or_404
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render
from django.http import HttpResponse
from django.forms import inlineformset_factory
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import *
from .forms import CreateUserForm
import joblib
from django.http import JsonResponse
import difflib
from django.http import JsonResponse
from webapp import apps as ac
from django.views.decorators.csrf import csrf_exempt
import json
from django.http import FileResponse
import re
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
import pickle
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import io

# Create your views here.
def registerPage(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        form = CreateUserForm()
        if request.method == 'POST':
            form = CreateUserForm(request.POST)
            if form.is_valid():
                form.save()
                user = form.cleaned_data.get('username')
                messages.success(request, 'Account was created for ' + user)
                return redirect('login')

        context = {'form': form}
        return render(request, 'accounts/register.html', context)

def loginPage(request):
    if request.user.is_authenticated:
        return redirect('home')
    else:
        if request.method == 'POST':
            username = request.POST.get('username')
            password = request.POST.get('password')

            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                messages.info(request, 'Username OR password is incorrect')

        context = {}
        return render(request, 'accounts/login.html', context)

def logoutUser(request):
    logout(request)
    return redirect('login')

@login_required(login_url='login')
def home(request):
    return render(request, 'accounts/index.html')

@login_required(login_url='login')
def movies(request):
    return render(request, 'accounts/medium_risk.html')

@login_required(login_url='login')
def movies1(request):
    return render(request, 'accounts/high_risk.html')


@login_required(login_url='login')
def yt_links(request):
    return render(request, 'accounts/youtube_links.html')

@login_required(login_url='login')
def assessment_view(request):
    return render(request, "accounts/quest.html", {"questions": questions})

from django.shortcuts import render

questions = [
    "Over the past 2 weeks, how often have you felt sad, empty, or hopeless?",
    "Have you lost interest or pleasure in activities you usually enjoy?",
    "Do you feel tired or have low energy most of the time?",
    "Are you having trouble sleeping or sleeping too much?",
    "Have you noticed changes in your appetite or weight recently?",
    "Do you feel worthless or guilty without a clear reason?",
    "Do you find it hard to concentrate on tasks like studying or conversations?",
    "Do you feel slowed down or unusually restless?",
    "Are you avoiding people or isolating yourself more than usual?",
    "Have you had thoughts of harming yourself or feeling that life is not worth living?"
]

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required(login_url='login')
def result_view(request):
    if request.method == "POST":
        responses = []

        for i in range(1, 11):
            val = int(request.POST.get(f"q{i}", 0))
            responses.append(val)

        total_score = sum(responses)

        print(total_score)

        # 3 Category Logic
        if total_score <= 10:
            category = "Low"
            suggestion = "You are showing minimal signs of depression. Maintain a healthy routine and stay active."
            template = "accounts/low_risk.html"

        elif total_score <= 15:
            category = "Medium"
            suggestion = "You may be experiencing moderate symptoms. Consider talking to someone and improving lifestyle habits."
            template = "accounts/result.html"

        else:
            category = "High"
            suggestion = "You are showing strong signs of depression. It is recommended to seek professional help."
            template = "accounts/result_2.html"

        # NOW create context (after variables are defined)
        context = {
            "score": total_score,
            "category": category,
            "suggestion": suggestion
        }

        return render(request, template, context)


def chatbot_page(request):
    return render(request, "accounts/chatbot_updated.html")

def services(request):
    return render(request, "accounts/services.html")

@login_required(login_url='login')
def home1(request):
    return render(request, 'accounts/products.html')

@login_required(login_url='login')
def feedback(request):
    return render(request, 'accounts/feedback.html')

@login_required(login_url='login')
def predict(request):
    sample_text = (request.POST.dict()['fulltextarea'])
    print(sample_text)
    # ------------------ Single Text Prediction ------------------
    tfidf_loaded = pickle.load(open("tfidf.pkl", "rb"))
    model_loaded = pickle.load(open("depression_rf_model.pkl", "rb"))
    import nltk
    from nltk.corpus import stopwords
    import pandas as pd
    import re
    res=ac.constructor(sample_text)
    print(res)
    nltk.download('stopwords')
    stop_words = set(stopwords.words('english'))

    def preprocess_text(text):
        text = text.lower()
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"[^a-z\s]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        text = " ".join([w for w in text.split() if w not in stop_words])
        return text

    sample_text_clean = preprocess_text(sample_text)

    sample_vector = tfidf_loaded.transform([sample_text_clean])
    Result = model_loaded.predict(sample_vector)[0]
    probability = model_loaded.predict_proba(sample_vector)[0]
    print(probability,"this is probability")

    print("\nInput Text:", sample_text)
    print("Prediction:")

    res = res['Stage']
    print(res)

    if res=="Stage 1: No Risk/Low Risk":
        return render(request, "accounts/low_risk.html")
    elif res=='Stage 2: No Risk/Medium Risk':
        return render(request, "accounts/result_2.html")
    else:
        return render(request, "accounts/Result.html", {"Result": res})


@login_required(login_url='login')
def productss(request):
    try:
        city = request.POST.dict()['val1']

        geolocator = Nominatim(user_agent="my_user_agent")
        country = "INDIA"

        loc = geolocator.geocode(city + ',' + country)

        # If location not found
        if loc is None:
            return render(request, "accounts/location_not_found.html")

        a = loc.latitude
        b = loc.longitude

        loaded_model = pickle.load(open('knn_model.sav', 'rb'))

        result = loaded_model.predict([[a, b]])

        hospital_name = result[0][0]
        address = result[0][1].replace('\xa0', ' ')
        phone = result[0][2]

        context = {
            "p1": hospital_name,
            "p2": address,
            "p3": phone
        }

        return render(request, "accounts/medical_reco.html", context)

    except Exception as e:
        print(e)
        return render(request, "accounts/error_page.html")

@csrf_exempt
def chatbot_response(request):
    if request.method == "POST":
        data = json.loads(request.body)
        user_message = data.get("user_message", "").lower()

        bot_reply = responses.get(user_message, disease_links.get(user_message, "Sorry, I don't understand that."))
        return JsonResponse({"bot_reply": bot_reply})

    return JsonResponse({"error": "Invalid request"}, status=400)

from django.shortcuts import render, redirect
from .forms import FeedbackForm
from .models import Feedback

from django.shortcuts import render
from django.http import JsonResponse
import random

from django.shortcuts import render
from django.http import JsonResponse
import random


def chatbot_view(request):

    # 👉 Show chatbot page
    if request.method == "GET":
        return render(request, "accounts/chatbot_updated.html")

    # 👉 Handle chatbot message
    if request.method == "POST":

        user_input = request.POST.get("message", "").lower()

        # ---------------- INTENTS ---------------- #
        intents = {
            "greeting": {
                "keywords": ["hello", "hi", "hey", "good morning", "good evening"],
                "responses": [
                    "Hi! How can I help you today?",
                    "Hello! How are you feeling today?",
                    "Hey! I'm here to support you."
                ]
            },

            "feeling_sad": {
                "keywords": ["sad", "depressed", "unhappy", "low", "cry"],
                "responses": [
                    "I'm really sorry you're feeling this way. Do you want to talk about it?",
                    "It’s okay to feel sad sometimes. I’m here for you.",
                    "Would you like to share what's bothering you?"
                ]
            },

            "stress": {
                "keywords": ["stress", "anxiety", "pressure", "tension", "overthinking"],
                "responses": [
                    "Try taking slow deep breaths. It really helps.",
                    "You're not alone. Want some stress relief tips?",
                    "Taking small breaks can reduce stress."
                ]
            },

            "lonely": {
                "keywords": ["lonely", "alone", "isolated"],
                "responses": [
                    "I'm here with you. You're not alone right now.",
                    "Would you like to talk about what’s making you feel this way?",
                    "Connecting with someone you trust might help too."
                ]
            },

            "motivation": {
                "keywords": ["motivate", "motivation", "inspire", "lazy"],
                "responses": [
                    "Small steps every day lead to big results.",
                    "You’ve handled tough days before, you can do it again.",
                    "Start small. Progress matters more than perfection."
                ]
            },

            "sleep": {
                "keywords": ["sleep", "insomnia", "not sleeping"],
                "responses": [
                    "Try avoiding screens before bedtime.",
                    "Deep breathing or calming music may help you sleep.",
                    "Maintain a fixed sleep schedule."
                ]
            },

            "diet": {
                "keywords": ["diet", "food", "nutrition"],
                "responses": [
                    "Include fruits, vegetables, and protein-rich foods.",
                    "Avoid too much junk food and stay hydrated.",
                    "Balanced meals improve both body and mind."
                ]
            },

            "exercise": {
                "keywords": ["exercise", "workout", "gym", "fitness"],
                "responses": [
                    "Even a 20-minute walk can boost your mood.",
                    "Exercise helps reduce stress and anxiety.",
                    "Start with light workouts and stay consistent."
                ]
            },

            "productivity": {
                "keywords": ["productive", "focus", "concentrate"],
                "responses": [
                    "Try breaking tasks into small steps.",
                    "Remove distractions and take short breaks.",
                    "Use a to-do list to stay organized."
                ]
            },

            "study": {
                "keywords": ["study", "exam", "learn"],
                "responses": [
                    "Try the Pomodoro technique for studying.",
                    "Take short breaks to stay fresh.",
                    "Consistency is key to learning."
                ]
            },

            "relationship": {
                "keywords": ["relationship", "breakup", "fight"],
                "responses": [
                    "Relationships can be tough. Want to talk about it?",
                    "Communication helps resolve many issues.",
                    "Take time to understand your feelings."
                ]
            },

            "self_doubt": {
                "keywords": ["not good enough", "failure", "useless"],
                "responses": [
                    "You are more capable than you think.",
                    "Everyone faces setbacks. It’s part of growth.",
                    "Be kind to yourself."
                ]
            },

            "panic": {
                "keywords": ["panic", "heart racing", "can't breathe"],
                "responses": [
                    "Try slow breathing: inhale for 4 seconds, exhale for 6.",
                    "You are safe. This feeling will pass.",
                    "Focus on your surroundings to ground yourself."
                ]
            },

            "bored": {
                "keywords": ["bored", "nothing to do"],
                "responses": [
                    "Maybe try music, a walk, or a short video.",
                    "Want me to suggest something fun?",
                    "You could try learning something new."
                ]
            },

            "suggestions": {
                "keywords": [
                    "suggest", "suggest me", "what should i do",
                    "good things", "feel better", "tips", "advice",
                    "tell me something good", "tell me good things",
                    "say something positive", "motivate me"
                ],
                "responses": [
                    "Here are some good things you can do right now:\n- Go for a short walk 🚶\n- Listen to your favorite music 🎵\n- Talk to someone you trust\n- Try deep breathing",
                    "Something positive for you 🌟:\n- Every day is a fresh start\n- Small progress is still progress\n- You are doing better than you think",
                    "Here are a few uplifting ideas:\n- Watch something you enjoy\n- Do a hobby you like\n- Write down 3 things you're grateful for\n- Take a short break and relax",
                    "Let me suggest some feel-good activities:\n- Get some sunlight ☀️\n- Drink water and stay hydrated\n- Do light exercise\n- Smile 😊"
                ]
            },

            "reduce_depression": {
                "keywords": [
                    "reduce depression", "come out of depression",
                    "how to get out of depression", "how to feel better",
                    "how to overcome depression", "deal with depression"
                ],
                "responses": [
                    "Take small steps daily, stay connected with people, and maintain a routine.",
                    "Try light exercise, good sleep, and talking to someone you trust.",
                    "Consider speaking to a mental health professional if possible."
                ]
            }
        }

        # ---------------- LOGIC ---------------- #

        # 🔴 Crisis Detection
        crisis_words = [
            "suicide", "kill myself", "end my life",
            "i want to die", "leave this life",
            "no reason to live", "give up", "tired of life"
        ]

        if any(word in user_input for word in crisis_words):
            return JsonResponse({
                "response": """I'm really sorry you're feeling this way. You’re not alone.

Please reach out to someone you trust or a professional.

Helpline (India): +91-9820466726"""
            })

        # 🟠 Depression Help
        if any(word in user_input for word in intents["reduce_depression"]["keywords"]):
            return JsonResponse({
                "response": random.choice(intents["reduce_depression"]["responses"])
            })

        # 🟢 Normal Intent Matching
        for name, intent in intents.items():
            if name == "reduce_depression":
                continue

            if any(keyword in user_input for keyword in intent["keywords"]):
                return JsonResponse({
                    "response": random.choice(intent["responses"])
                })

        # Default response
        return JsonResponse({
            "response": random.choice([
                "I'm here to listen. Tell me more.",
                "Can you explain that a bit more?",
                "I didn’t fully understand, but I’m here for you."
            ])
        })

def feedback_view(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, "accounts/feedback_success.html")  # Redirect to success page
    else:
        form = FeedbackForm()

    return render(request, "accounts/feedback.html", {"form": form})


