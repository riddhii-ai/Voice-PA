import speech_recognition as sr
import pyttsx3
import requests
import datetime
import os

# ---------------- TEXT TO SPEECH SETUP ----------------
engine = pyttsx3.init()

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# ---------------- SPEECH RECOGNITION ----------------
def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        speak("I am listening")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio)
        print("You said:", command)
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I could not understand.")
        return ""
    except sr.RequestError:
        speak("Speech service is not available.")
        return ""

# ---------------- WEATHER FUNCTION ----------------
def get_weather(city):
    api_key = "2d0ea789fa7e9a6926ef04401becd065"   # Put your API key here
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    response = requests.get(url)
    print("Status Code:", response.status_code)

    data = response.json()
    print(data)

    try:
        response = requests.get(url)
        data = response.json()

        if data["cod"] != 200:
            speak("City not found.")
            return

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]

        result = f"The weather in {city} is {desc} with temperature {temp} degree Celsius."
        speak(result)

    except Exception as e:
        speak("Unable to fetch weather right now.")
        print(e)

# ---------------- NEWS FUNCTION ----------------
def get_news():
    api_key = "2bcb6badf7df4583879e7cf8b04da959"

    url = f"https://newsapi.org/v2/everything?q=tesla&from=2026-05-28&sortBy=publishedAt&apiKey=2bcb6badf7df4583879e7cf8b04da959"

    try:
        response = requests.get(url)
        print("Status:", response.status_code)

        data = response.json()
        print(data)     

        if data["status"] != "ok":
            speak(data.get("message", "API Error"))
            return

        articles = data.get("articles", [])

        if len(articles) == 0:
            speak("No news found.")
            return

        speak("Here are the latest headlines.")

        for article in articles[:5]:
            print(article["title"])
            speak(article["title"])

    except Exception as e:
        print(e)
        speak("Unable to fetch news.")
# ---------------- REMINDER FUNCTION ----------------
def set_reminder(reminder_text):
    with open("reminders.txt", "a", encoding="utf-8") as file:
        file.write(reminder_text + "\n")
    speak(f"Reminder saved: {reminder_text}")

def show_reminders():
    if not os.path.exists("reminders.txt"):
        speak("No reminders found.")
        return

    with open("reminders.txt", "r", encoding="utf-8") as file:
        reminders = file.readlines()

    if not reminders:
        speak("No reminders available.")
    else:
        speak("Your reminders are:")
        for i, reminder in enumerate(reminders, start=1):
            speak(f"Reminder {i}: {reminder.strip()}")

# ---------------- TIME FUNCTION ----------------
def tell_time():
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The current time is {current_time}")

# ---------------- MAIN ASSISTANT LOOP ----------------
def run_assistant():
    speak("Hello! I am your personal assistant.")

    while True:
        command = listen()

        if "weather" in command:
            if "in" in command:
                city = command.split("in")[-1].strip()
            else:
                city = "Jaipur"   # default city

            get_weather(city)

        elif "news" in command:
            get_news()

        elif "reminder" in command:
            reminder_text = command

            reminder_text = reminder_text.replace("set reminder", "")
            reminder_text = reminder_text.replace("set a reminder", "")
            reminder_text = reminder_text.replace("to", "")

            reminder_text = reminder_text.strip()

            set_reminder(reminder_text)
        elif "show reminders" in command:
            show_reminders()

        elif "time" in command:
            tell_time()

        elif "exit" in command or "stop" in command or "bye" in command:
            speak("Goodbye!")
            break

        elif command != "":
            speak("Sorry, I can perform weather, news, reminders, and time tasks only.")

# ---------------- RUN ----------------
if __name__ == "__main__":
    run_assistant()