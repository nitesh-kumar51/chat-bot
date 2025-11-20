import os
import re
import json
import time
import random
import nltk
import openai
import pyttsx3
import requests
import speech_recognition as sr
from datetime import datetime, timezone
from nltk.corpus import wordnet
from spellchecker import SpellChecker

# Suppress TF warnings
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"

import warnings
import logging

warnings.filterwarnings("ignore")
logging.getLogger("tensorflow").setLevel(logging.ERROR)
logging.getLogger("tf_keras").setLevel(logging.ERROR)

from transformers import pipeline
from dotenv import load_dotenv

# ================== Load API Keys ==================
load_dotenv("C:\\Nitesh\\Git work\\chat-bot\\API.env")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

# ================== Init Components ==================
spell = SpellChecker()
history = []
recognizer = sr.Recognizer()
mic = sr.Microphone()

# Load emotion detection model
print("Loading emotion detection model...")
emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base"
)
print("Emotion model loaded ✅")

# ================== Load Responses ==================
RESPONSES_PATH = "C:\\Nitesh\\Git work\\chat-bot\\responses.json"

try:
    with open(RESPONSES_PATH, "r") as f:
        responses = json.load(f)
except FileNotFoundError:
    responses = {"bye": ["Goodbye!"], "default": ["I'm listening..."]}
    print("responses.json not found — using fallback responses.")

# ================== Utility Functions ==================
def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def bot_typing():
    print("Bot is typing...", end="", flush=True)
    time.sleep(1.2)
    print("\r" + " " * 20 + "\r", end="")

def log_conversation(user_message, bot_response, log_file="chat_log.jsonl"):
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_message": user_message,
        "bot_response": bot_response
    }
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

def detect_emotion(text):
    try:
        result = emotion_model(text)[0]
        return result["label"].lower()
    except Exception:
        return "neutral"

# ================== Perplexity API ==================
def get_perplexity_response(user_input):
    if not PERPLEXITY_API_KEY:
        return None

    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "sonar",
        "messages": [
            {"role": "system", "content": "You are a helpful and friendly assistant."},
            {"role": "user", "content": user_input}
        ]
    }

    try:
        response = requests.post(
            "https://api.perplexity.ai/chat/completions",
            headers=headers,
            json=payload,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()
        return None

    except Exception:
        return None

# ================== OpenAI fallback ==================
def get_openai_fallback(user_input):
    if not OPENAI_API_KEY:
        return "Sorry, I cannot respond right now (missing API key)."

    try:
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a friendly and empathetic chatbot."},
                {"role": "user", "content": user_input}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "I'm having trouble answering. Try again?"

# ================== Core Logic ==================
def chatbot_response(user_input, use_speech=True):
    cleaned = re.sub(r"[^\w\s]", "", user_input.lower())
    tokens = [spell.correction(w) for w in nltk.word_tokenize(cleaned)]

    history.append(user_input.lower())

    # direct keyword match
    for word in tokens:
        if word in responses:
            reply = random.choice(responses[word])
            if not use_speech: bot_typing()
            print("\nBot:", reply)
            if use_speech: speak(reply)
            log_conversation(user_input, reply)
            return

    # wordnet synonym match
    for word in tokens:
    # Get synsets for the word
        synsets = wordnet.synsets(word)
    
        if synsets:
            for syn in synsets:
                for lemma in syn.lemmas():
                    name = lemma.name().lower()  # Safely access lemma name
                    if name in responses:
                        reply = random.choice(responses[name])
                        if not use_speech: bot_typing()
                        print("\nBot:", reply)
                        if use_speech: speak(reply)
                        log_conversation(user_input, reply)
                        return


    # Perplexity → OpenAI fallback
    reply = get_perplexity_response(user_input) or get_openai_fallback(user_input)

    if not use_speech: bot_typing()
    print("\nBot:", reply)
    if use_speech: speak(reply)
    log_conversation(user_input, reply)

# ================== Voice Input ==================
def get_audio_input():
    with mic as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        return text
    except sr.UnknownValueError:
        print("Sorry, I didn't catch that.")
        return None
    except sr.RequestError:
        print("Speech service unavailable.")
        return None

# ================== Chat Interface ==================
print("\nWelcome! You can chat by typing or speaking.")
mode = ""

while mode not in ["full", "text"]:
    mode = input(
        "Choose chat mode:\n"
        "  full  → voice input + voice output\n"
        "  text  → typing only\n"
        "Your choice: "
    ).strip().lower()

use_speech = (mode == "full")
print(f"\nChat mode set to '{mode}'. Type or say 'bye' to exit.\n")

initial_msg = "Hello! I'm here if you need someone to talk to."
if not use_speech: bot_typing()
print("Bot:", initial_msg)
if use_speech: speak(initial_msg)
log_conversation("", initial_msg)

# ================== Main Loop ==================
try:
    while True:
        user_input = get_audio_input() if use_speech else input("You: ")

        if not user_input:
            user_input = input("Please type your message: ")

        if user_input.lower() == "bye":
            farewell = random.choice(responses.get("bye", ["Goodbye!"]))
            if not use_speech: bot_typing()
            print("\nBot:", farewell)
            if use_speech: speak(farewell)
            log_conversation(user_input, farewell)
            break

        emotion = detect_emotion(user_input)
        print(f"(Detected emotion: {emotion})")

        if emotion in responses:
            reply = random.choice(responses[emotion])
            if not use_speech: bot_typing()
            print("\nBot:", reply)
            if use_speech: speak(reply)
            log_conversation(user_input, reply)
        else:
            chatbot_response(user_input, use_speech)

except KeyboardInterrupt:
    print("\nBot: Take care! Exiting chat.")
