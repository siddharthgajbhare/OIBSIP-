"""Task 1 - Voice Assistant (Advanced tier).

Install:  pip install SpeechRecognition pyttsx3 pyaudio requests
          (PyAudio: Windows `pip install pyaudio`; macOS `brew install portaudio` first;
           Linux `sudo apt install portaudio19-dev python3-pyaudio espeak`)
Run:      python voice_assistant.py           (microphone)
          python voice_assistant.py --text    (type commands instead - handy for testing)
Environment variables (optional, Advanced features):
  OPENWEATHER_API_KEY   weather
  EMAIL_ADDRESS / EMAIL_PASSWORD   dummy SMTP account (Gmail app password); SMTP_HOST, SMTP_PORT
Custom commands live in custom_commands.json (see README).
"""
import datetime
import difflib
import json
import os
import re
import smtplib
import sys
import threading
import webbrowser
from email.message import EmailMessage
from urllib.parse import quote_plus

import requests

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_commands.json")
KB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_base.json")

# ---------------- speech I/O ----------------
TEXT_MODE = "--text" in sys.argv
_engine = None


def speak(text):
    global _engine
    print("Assistant:", text)
    if TEXT_MODE:
        return
    try:
        import pyttsx3
        if _engine is None:
            _engine = pyttsx3.init()
        _engine.say(text)
        _engine.runAndWait()
    except Exception:
        pass  # fall back to printed text if no TTS engine is available


def listen():
    """Return recognised text (lower-case) or '' if nothing understood."""
    if TEXT_MODE:
        return input("You: ").strip().lower()
    import speech_recognition as sr
    rec = sr.Recognizer()
    try:
        with sr.Microphone() as mic:
            rec.adjust_for_ambient_noise(mic, duration=0.5)
            print("Listening...")
            audio = rec.listen(mic, timeout=6, phrase_time_limit=10)
        return rec.recognize_google(audio).lower()
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        speak("The speech service is unavailable. Check your internet connection.")
        return ""
    except OSError:
        speak("I can't access a microphone. Run with --text to type instead.")
        raise SystemExit(1)


# ---------------- natural language understanding ----------------
# Each intent has example phrases; the utterance is scored by word overlap and
# fuzzy matching, so "what's the hour right now" still maps to the time intent.
INTENTS = {
    "greet": ["hello", "hi there", "hey assistant", "good morning", "good evening"],
    "time": ["what time is it", "tell me the current time", "what's the hour right now"],
    "date": ["what is today's date", "what day is it today", "tell me the date"],
    "search": ["search for python tutorials", "google something", "look up on the web", "search the web for"],
    "weather": ["what's the weather in london", "how is the weather", "will it rain today", "temperature outside"],
    "reminder": ["remind me in 10 minutes", "set a reminder for 5 seconds", "set a timer", "wake me up in an hour"],
    "email": ["send an email", "email someone", "write a mail to"],
    "question": ["who is albert einstein", "what is photosynthesis", "tell me about the moon", "who was napoleon"],
    "add_command": ["add a custom command", "teach you a new command", "create new command"],
    "exit": ["goodbye", "exit", "quit", "stop listening", "bye"],
}
STOP = set("the a an is it to of me for on in please can you what's whats".split())


def tokens(s):
    return [w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP]


def classify_intent(utterance):
    u = tokens(utterance)
    if not u:
        return None, 0.0
    best, best_score = None, 0.0
    for intent, examples in INTENTS.items():
        for ex in examples:
            e = tokens(ex)
            if not e:
                continue
            hits = sum(1 for w in u if difflib.get_close_matches(w, e, n=1, cutoff=0.8))
            score = hits / max(len(e), 1)
            if score > best_score:
                best, best_score = intent, score
    # strong cue words resolve ties for free-form phrases
    cues = {"weather": "weather", "rain": "weather", "remind": "reminder", "timer": "reminder",
            "email": "email", "mail": "email", "search": "search", "google": "search",
            "time": "time", "date": "date", "bye": "exit", "goodbye": "exit"}
    for w in u:
        if w in cues:
            return cues[w], 1.0
    return (best, best_score) if best_score >= 0.5 else (None, best_score)


# ---------------- features ----------------
def tell_time():
    speak("It is " + datetime.datetime.now().strftime("%I:%M %p"))


def tell_date():
    speak("Today is " + datetime.datetime.now().strftime("%A, %d %B %Y"))


def web_search(utterance):
    topic = re.sub(r"^(please )?(search|google|look up)( the web| online)?( for| about| on)?", "", utterance).strip()
    if not topic:
        speak("What should I search for?")
        topic = listen()
    if topic:
        speak(f"Searching the web for {topic}")
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(topic))


def get_weather(utterance):
    key = os.environ.get("OPENWEATHER_API_KEY")
    if not key:
        speak("Please set the OPENWEATHER API KEY environment variable first.")
        return
    m = re.search(r"\b(?:in|for|at)\s+([a-z ]+)$", utterance)
    city = m.group(1).strip() if m else None
    if not city:
        speak("Which city?")
        city = listen()
    try:
        r = requests.get("https://api.openweathermap.org/data/2.5/weather",
                         params={"q": city, "appid": key, "units": "metric"}, timeout=8)
        if r.status_code == 404:
            speak(f"I couldn't find {city}.")
        elif r.status_code != 200:
            speak("The weather service returned an error.")
        else:
            d = r.json()
            speak(f"In {d['name']} it is {d['main']['temp']:.0f} degrees Celsius with "
                  f"{d['weather'][0]['description']} and humidity {d['main']['humidity']} percent.")
    except requests.RequestException:
        speak("I couldn't reach the weather service.")


UNITS = {"second": 1, "seconds": 1, "minute": 60, "minutes": 60, "hour": 3600, "hours": 3600}
NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "ten": 10, "fifteen": 15, "twenty": 20, "thirty": 30}


def parse_duration(text):
    """'10 minutes' / 'an hour' / 'five seconds' -> seconds (or None)."""
    total = 0
    for num, unit in re.findall(r"(\d+|[a-z]+)\s+(seconds?|minutes?|hours?)", text):
        n = int(num) if num.isdigit() else NUMBER_WORDS.get(num)
        if n:
            total += n * UNITS[unit]
    return total or None


def set_reminder(utterance):
    secs = parse_duration(utterance)
    if not secs:
        speak("For how long? For example, 10 minutes.")
        secs = parse_duration(listen())
    if not secs:
        speak("Sorry, I didn't catch the duration.")
        return
    label = re.sub(r".*?(?:to|about)\s+", "", utterance) if re.search(r"\b(to|about)\b", utterance) else "your timer"

    def alert():
        print("\a")  # audible bell
        speak(f"Reminder: {label} is up!")

    t = threading.Timer(secs, alert)
    t.daemon = True
    t.start()
    speak(f"Okay, I will remind you in {secs} seconds.")


def send_email():
    addr, pw = os.environ.get("EMAIL_ADDRESS"), os.environ.get("EMAIL_PASSWORD")
    if not addr or not pw:
        speak("Set EMAIL ADDRESS and EMAIL PASSWORD for a test account first.")
        return
    speak("Who is the recipient? Please say or type the full address.")
    to = listen().replace(" at ", "@").replace(" dot ", ".").replace(" ", "")
    if "@" not in to:
        speak("That doesn't look like an email address.")
        return
    speak("What is the subject?")
    subject = listen()
    speak("What should the message say?")
    body = listen()
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = addr, to, subject or "(no subject)"
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL(os.environ.get("SMTP_HOST", "smtp.gmail.com"),
                             int(os.environ.get("SMTP_PORT", 465)), timeout=10) as s:
            s.login(addr, pw)
            s.send_message(msg)
        speak("Email sent.")
    except (smtplib.SMTPException, OSError) as e:
        speak("I couldn't send the email.")
        print("Details:", e)


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def answer_question(utterance):
    kb = load_json(KB_FILE, {})
    for key, ans in kb.items():
        if key in utterance:
            speak(ans)
            return
    topic = re.sub(r"^(who is|who was|what is|what are|tell me about|define)\s+", "", utterance).strip()
    try:
        r = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote_plus(topic.replace(" ", "_")),
                         timeout=8, headers={"User-Agent": "VoiceAssistant/1.0"})
        if r.status_code == 200 and r.json().get("extract"):
            speak(". ".join(r.json()["extract"].split(". ")[:2]))
            return
    except (requests.RequestException, ValueError):
        pass
    speak("I don't know that one yet.")


def add_custom_command():
    speak("What phrase should trigger the command?")
    phrase = listen()
    speak("What should I reply?")
    reply = listen()
    if phrase and reply:
        cmds = load_json(CONFIG_FILE, {})
        cmds[phrase] = reply
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cmds, f, indent=2)
        speak(f"Saved. When you say {phrase}, I will say {reply}.")
    else:
        speak("I didn't get that, so nothing was saved.")


def handle(utterance):
    """Return False to stop the assistant."""
    custom = load_json(CONFIG_FILE, {})
    for phrase, reply in custom.items():
        if phrase.lower() in utterance:
            speak(reply)
            return True
    for key, ans in load_json(KB_FILE, {}).items():
        if key in utterance:
            speak(ans)
            return True
    intent, _ = classify_intent(utterance)
    if intent == "greet":
        speak("Hello! How can I help you today?")
    elif intent == "time":
        tell_time()
    elif intent == "date":
        tell_date()
    elif intent == "search":
        web_search(utterance)
    elif intent == "weather":
        get_weather(utterance)
    elif intent == "reminder":
        set_reminder(utterance)
    elif intent == "email":
        send_email()
    elif intent == "question":
        answer_question(utterance)
    elif intent == "add_command":
        add_custom_command()
    elif intent == "exit":
        speak("Goodbye!")
        return False
    else:
        speak("Sorry, I didn't understand that. Could you repeat?")
    return True


def main():
    speak("Hello, I am your voice assistant. How can I help?")
    while True:
        text = listen()
        if not text:
            speak("I didn't catch that. Could you please repeat?")
            continue
        if not handle(text):
            break


if __name__ == "__main__":
    main()
