import speech_recognition as sr
import datetime
import webbrowser
import pywhatkit
import pyautogui
import urllib.parse
import os
import winsound
import asyncio
import edge_tts
from playsound import playsound
import time
import requests
from face_auth import verify_face
import cv2
import numpy as np
import sys
from plyer import notification
import psutil
import threading
time.sleep(8)

#-----FACE CASCADE------
#face_cascade = cv2.CascadeClassifier(
    #cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
#)

# ================= CONFIG =================
VOICE = "en-IN-NeerjaNeural"
  # Female: en-IN-NeerjaNeural
WAKE_WORD = "jarvis"

# ================= STARTUP DELAY =================
time.sleep(3)

# ================= STARTUP SOUND =================
winsound.Beep(800, 300)
winsound.Beep(1200, 300)

#------MESSAGE READ COMMAND-----

last_message = {
    "app": None,
    "text": None
}

# ================= SPEAK =================
async def _speak_async(text):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save("voice.mp3")
    playsound("voice.mp3")
    os.remove("voice.mp3")

def speak(text):
    print("Jarvis:", text)
    asyncio.run(_speak_async(text))
    time.sleep(0.2)
#-------BATTERY PERCENTAGE------
def battery_announcer():
    while True:
        battery = psutil.sensors_battery()
        if battery:
            percent = battery.percent
            plugged = battery.power_plugged

            if plugged:
                speak(f"Battery is {percent} percent and charging.")
            else:
                speak(f"Battery is {percent} percent.")

        time.sleep(180)  # 30 minutes = 1800 seconds
    
# ================= LISTEN =================
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.4)
        try:
            audio = r.listen(source, timeout=3, phrase_time_limit=4)
        except sr.WaitTimeoutError:
            return ""

    try:
        text = r.recognize_google(audio, language="en-in")
        print("You:", text)
        return text.lower()
    except:
        return ""
    
    #===========MESSAGE CALL FUNCTION =======
def announce_message(app, text):
      last_message["app"] = app
      last_message["text"] = text

      speak(f"You have a new message from {app}. Say read or cancel.")

    # ================= WEATHER =================
WEATHER_API_KEY = "f267a63b06033bf1b821f35c1668c1f4"

def get_weather_by_city(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        res = requests.get(url, timeout=5)
        data = res.json()

        if data["cod"] != 200:
            speak(f"I could not find weather for {city}")
            return

        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]
        desc = data["weather"][0]["description"]

        speak(
            f"Weather in {city}. "
            f"Temperature {temp} degree celsius. "
            f"Humidity {humidity} percent. "
            f"Wind speed {wind} meters per second. "
            f"Condition is {desc}."
        )

    except:
        speak("Unable to fetch weather right now")

#--------App open function------
def open_spotify():
    try:
        os.startfile("spotify:")
    except:
        speak("Spotify not installed")
        return
    #Spotify ko load hone ka time
    time.sleep(4) 

    # Spotify ka active media player 
    pyautogui.press("playpause")
    time.sleep(0.5)
    pyautogui.press("playpause")

def open_vscode():
    try:
        os.startfile("code")
    except:
        speak("VS Code not found")    

 #-------FACE AUTHENTICATION-------
        speak("Please look at the camera")

if verify_face():
   speak("Face detected. Welcome back.")
else:
    speak("Face not recognized. Access denied.")
    exit()
 
# ================= GREETING =================
hour = datetime.datetime.now().hour
if hour < 12:
    speak("Good morning Sir. System online.")
elif hour < 18:
    speak("Good afternoon Sir. System online.")
else:
    speak("Good evening Sir. System online.")

speak("Say hey Jarvis to wake me up.")
             
# ================= MEMORY =================
memory = {"last_song": None}
awake = False

# ================= MAIN LOOP =================
while True:
    query = listen()
    if query == "":
        continue

    # -------- WAKE --------
    if not awake:
        if WAKE_WORD in query:
            winsound.Beep(1000, 200)
            awake = True
            speak("Yes Sir, I am listening.")
        continue

    # -------- SLEEP --------
    if "sleep" in query:
        speak("Going to sleep.")
        awake = False
        continue

    # -------- EXIT --------
    if "exit" in query or "bye" in query:
        speak("Goodbye Sir.")
        break

    #-------MESSAGE READ OR IGNORE-------
    elif "read" in query and last_message["text"]:
        speak(f"Message says {last_message['text']}")
        last_message["app"] = None
        last_message["text"] = None

    elif "cnacel" in query:
        speak("okay,message ignored.")
        last_message["app"] = None
        last_message["text"] = None 

 
    elif "test message" in query:
      announce_message("Phone Link", "Hey, where are you?")
       
    # -------- TIME / DATE --------
    if "time" in query:
        speak("The time is " + datetime.datetime.now().strftime("%I:%M %p"))

    elif "date" in query:
        speak("Today's date is " + datetime.datetime.now().strftime("%d %B %Y"))

    #------weather forcaste--------
    elif "weather" in query or "temperature" in query:
        speak("Which city weather do you want?")
        city = listen()

        if city != "":
            speak(f"Getting weather for {city}")
            get_weather_by_city(city)
        else:
            speak("I did not hear the city name")
    
    #-------UNIVERSAL MEDIA STOP------
    elif "stop" in query or "pause" in query or "stop app" in query or "stop song" in query:
        speak("Okay, pausing what's playing")
        pyautogui.press("playpause")

    elif  "play again" in query:
        speak("Okay,again playing what's played")
        pyautogui.press("playpause")   

    # -------- OPEN --------
    elif "open spotify" in query:
        speak("Opening Spotify")
        open_spotify()

    elif "open vscode" in query or "open vs code" in query:
        speak("Opening Visual Studio Code")
        open_vscode()    

    elif "open youtube" in query:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open google" in query:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    # -------- SEARCH --------
    elif "search" in query:
        q = query.replace("search", "").strip()
        speak(f"Searching {q}")
        webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(q))
    #----spotify control-----
    elif "play spotify" in query or "start song" in query:
      speak("Playing music on Spotify")
      open_spotify() 
    
    # -------- PLAY SONG --------
    elif query.startswith("play"):
        song = query.replace("play", "").strip()
        if song:
            memory["last_song"] = song
            speak(f"Playing {song}")
            pywhatkit.playonyt(song)
        else:
            speak("Please tell me the song name")

    # -------- MUSIC CONTROLS --------
    elif "next " in query:
        speak("Playing next song")
        pyautogui.hotkey("shift", "n")

    elif "previous song" in query or "back song" in query:
        speak("Playing previous song")
        pyautogui.hotkey("shift", "p")

    elif "repeat" in query:
        speak("Repeating the song")
        pyautogui.hotkey("shift", "r")

    elif "song stop " in query or " song pause " in query:
        speak("Pausing the song")
        pyautogui.press("space")

    elif "start again" in query or "resume " in query:
        speak("Resuming the song")
        pyautogui.press("space")

    # -------- TAB / WINDOW CONTROL --------
    elif "minimise window" in query:
        speak("Minimising window")
        pyautogui.hotkey("win", "down")

    elif "maximise window" in query:
        speak("Maximising window")
        pyautogui.hotkey("win", "up")

    elif "close window" in query or "close tab" in query:
        speak("Closing window")
        pyautogui.hotkey("alt", "f4")

    elif "split screen left" in query:
        speak("Split screen left")
        pyautogui.hotkey("win", "left")

    elif "split screen right" in query:
        speak("Split screen right")
        pyautogui.hotkey("win", "right")

    # -------- VOLUME --------
    elif "volume up" in query:
        speak("Increasing volume")
        for __ in range(5):
           pyautogui.press("volumeup")
           time.sleep(0.1)

    elif "volume down" in query:
        speak("Decreasing volume")
        for __ in range(5):
            pyautogui.press("volumedown")
            time.sleep(0.1)

    elif "mute" in query:
        speak("Muted")
        pyautogui.press("volumemute")
        
    #----Spotify App control-------
    elif "play spotify" in query or "pause spotify" in query:
        speak("Toggling Spotify playback")
        pyautogui.press("playpause")

    elif "next song" in query or "next spotify" in query:
        speak("Next song")
        pyautogui.press("nexttrack")

    elif "previous song" in query or "previous spotify" in query:
        speak("Previous song")
        pyautogui.press("prevtrack")

    elif "stop spotify" in query :
        speak("Stopping music")
        pyautogui.press("playpause")               

    # -------- SYSTEM CONTROL --------
    elif "lock system" in query:
        speak("Locking the system")
        os.system("rundll32.exe user32.dll,LockWorkStation")

    elif "restart system" in query:
        speak("Restarting the system in five seconds")
        os.system("shutdown /r /t 5")

    elif "shutdown system" in query:
        speak("Shutting down the system in five seconds")
        os.system("shutdown /s /t 5")

    elif "cancel shutdown" in query:
        speak("Shutdown cancelled")
        os.system("shutdown /a")

    # -------- FALLBACK --------
    else:
        speak("I heard you but command is not assigned yet.")
