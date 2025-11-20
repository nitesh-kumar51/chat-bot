🧠 ChatSense – Emotion-Aware AI Chatbot

A locally-runnable AI chatbot built in Python with emotion detection, voice support, and API-powered intelligent responses.
The bot understands emotions like sadness, stress, anxiety, happiness, boredom, etc., and responds empathetically.

🚀 Features
🗣️ Two Chat Modes

Full Mode → Voice input + Voice output

Text Mode → Keyboard only, no microphone required

😊 Emotion Detection

Uses a Transformer model (j-hartmann/emotion-english-distilroberta-base) to classify feelings such as:

Sad

Stress

Anxiety

Angry

Motivation

Tired

Gratitude

Happy
…and more.

🤖 Smart Fallback Response System

Keyword / synonym matching using:

✔ responses.json

✔ Spell correction

✔ WordNet synonyms

Fallbacks include:

Perplexity AI API for intelligent answers.

OpenAI API (GPT) when Perplexity fails.

🔊 Text-to-Speech

The chatbot can speak replies using pyttsx3.

🎙️ Speech Recognition

Uses Google Speech Recognition for voice input.

🧾 Conversation Logging

All chats are saved in:
chat_log.jsonl
(JSON Lines format → each line = one JSON record)

📦 Project Structure
chat-bot/
│── main.py
│── responses.json
│── requirements.txt
│── .gitignore
│── API.env          (not committed – contains API keys)
│── chat_log.jsonl   (auto-created)

🔐 Setup (Important)
1️⃣ Install Requirements

Run the following command to install the dependencies:

pip install -r requirements.txt

2️⃣ Create API.env

Create a file named API.env in the project root directory, and add the following:

OPENAI_API_KEY=your_openai_key_here
PERPLEXITY_API_KEY=your_perplexity_key_here

3️⃣ (Optional) Download NLTK Resources

Run the following code once in Python to download necessary resources:

import nltk
nltk.download('punkt')
nltk.download('wordnet')

▶️ Run the Chatbot

To start the chatbot, run the following command:

python main.py


You will be prompted to choose a chat mode:

full → Voice input/output

text → Typing only

📝 How Responses Work

You can customize the replies in responses.json. Example:

{
  "hello": [
    "Hi! How are you today?",
    "Hello! What's on your mind?"
  ],
  "sad": [
    "I'm sorry you're feeling this way. Want to talk about it?"
  ],
  "bye": [
    "Goodbye! Take care."
  ]
}


The bot will:

✔ Match keywords

✔ Match synonyms (using WordNet)

✔ Detect emotions

✔ Fallback to Perplexity/OpenAI when necessary

📁 Why chat_log.jsonl Format?

JSONL = JSON Lines format
Each line is a separate JSON object, which makes it:

Great for logging chat history

Easy to use for training future ML models

Example:

{"timestamp": "...", "user_message": "hi", "bot_response": "Hello!"}
{"timestamp": "...", "user_message": "I'm sad", "bot_response": "I'm here for you."}

❤️ Future Improvements (Ideas)

Web UI using Flask / React

Fine-tuned emotion-aware model

More emotions + personalized memory

Local LLM integration (Llama, Mistral)

🙌 Acknowledgements

HuggingFace Transformers

NLTK

SpeechRecognition

Perplexity AI

OpenAI