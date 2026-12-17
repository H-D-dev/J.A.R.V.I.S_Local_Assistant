import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import music_library
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from client import ask_gemini, ask_gemini_with_screen
import pygetwindow as gw
from My_API import news_API as news_API




r = sr.Recognizer()
engine = pyttsx3.init()
newsapi = "news_API" 

def speak(text):
    engine.setProperty('rate', 165)
    engine.say(text)
    engine.runAndWait()

def closing_app(a : str):
    closed = False
    for windows in gw.getAllWindows():
        if a.lower() in windows.title.lower():
            windows.close()
            closed = True
    if closed:
        speak(f"Closing {a}")     
    else:
        speak(f"{a} is not open right now")
            


def read_rss_headlines(rss_url, count=3):
    r = requests.get(rss_url)
    if r.status_code == 200:
        root = ET.fromstring(r.content)
        items = root.findall(".//item")
        for i, item in enumerate(items[:count], start=1):
            title = item.find("title").text
            if title:
                clean_title = title.rsplit(" - ", 1)[0]
                print(f"{i}. {clean_title}")
                speak(clean_title)
    else:
        speak("Sorry, I could not fetch those headlines right now.")

# All the commands
def processcommand(c):
    if "open google" in c.lower() or "opengoogle" in c.lower(): 
        webbrowser.open_new_tab("https://google.com")
        speak("Opening google")
    elif "open youtube" in c.lower() or "openyoutube" in c.lower():
        os.startfile(r"C:\Users\MY PC\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Chrome Apps\YouTube.lnk")
        speak("Opening youtube")
    elif c.lower().startswith("close"):
        app_name = c.lower().removeprefix("close").strip()
        closing_app(app_name)
         
  
    elif "open snipping tool" in c.lower():
        os.startfile(r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Accessories\Snipping Tool.lnk") 
        speak("opening snippping tool")
    elif c.lower().startswith("play"):
        song = c.lower().removeprefix("play").strip()
        if song in music_library.music.keys():
            speak(f"opening song {song}")
            link = music_library.music[song]
            webbrowser.open(link)
        else:
            print(f"The song {song} is not present in the library")
    elif "news" in c.lower():
        base_url = "https://newsapi.org"
        india_endpoint = base_url + "/v2/" + "everything"
        world_endpoint = base_url + "/v2/" + "top-headlines"

        # 1. Major India Headlines
        print("\n--- Major India Headlines ---")
        speak("Here are the major news headlines from India.")
        r_india = requests.get(
            india_endpoint,
            params={
                "q": "India",
                "sortBy": "publishedAt",
                "language": "en",
                "apiKey": newsapi,
                "pageSize": 3
            }
        )
        if r_india.status_code == 200:
            for i, article in enumerate(r_india.json().get("articles", []), start=1):
                title = article.get("title")
                if title:
                    clean_title = title.rsplit(" - ", 1)[0]
                    print(f"{i}. {clean_title}")
                    speak(clean_title)
        else:
            print("India News Error:", r_india.status_code)
            speak("Sorry, I could not fetch India news right now.")

        # 2. Major World Headlines
        print("\n--- Major World Headlines ---")
        speak("And here are the major news headlines from around the world.")
        r_world = requests.get(
            world_endpoint,
            params={
                "country": "us",
                "apiKey": newsapi,
                "pageSize": 3
            }
        )
        if r_world.status_code == 200:
            for i, article in enumerate(r_world.json().get("articles", []), start=1):
                title = article.get("title")
                if title:
                    clean_title = title.rsplit(" - ", 1)[0]
                    print(f"{i}. {clean_title}")
                    speak(clean_title)
        else:
            print("World News Error:", r_world.status_code)
            speak("Sorry, I could not fetch world news right now.")
    elif "time" in c.lower():
        now = datetime.now()
        current_time = now.strftime("%I:%M %p")
        print(f"Current Time: {current_time}")
        speak(f"The current time is {current_time}")
    elif "date" in c.lower() or "day" in c.lower():
        now = datetime.now()
        current_date = now.strftime("%A, %B %d, %Y")
        print(f"Today's Date: {current_date}")
        speak(f"Today is {current_date}")
    elif "open whatsapp" in c.lower():
        os.startfile(r"C:\Users\MY PC\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Chrome Apps\WhatsApp Web.lnk")
        speak("opening whatsapp")
    elif "shutdown pc" in c.lower() or "shut down pc" in c.lower() or "shutdown computer" in c.lower() or "shut down computer" in c.lower():
        speak("Shutting down your PC in 5 seconds. Goodbye sir.")
        os.system("shutdown /s /t 5")
        os._exit(0)    
    elif "shutdown" in c.lower() or "shut down" in c.lower():
        speak("Thank you sir for using me, have a nice day.")
        speak("System shut down successful.")
        closed = False
        for windows in gw.getAllWindows():
            if "visual studio code" in windows.title.lower():
                windows.close()
                closed = True
        os._exit(0)
    elif any(word in c for word in ["screen", "what am i looking at", "read this", "explain this", "fix this error"]):
        speak("Let me take a look at your screen.")
        answer = ask_gemini_with_screen(c)
        speak(answer)
    
    else:   #AI handle the task here:
    
        answer = ask_gemini(c)
        print("Jarvis:", answer)
        speak(answer)     





if __name__ == "__main__":
    speak("Initializing Jarvis......")
    r.pause_threshold = 0.5  # Wait 1s of silence before ending a phrase
    r.dynamic_energy_threshold = True   # Automatically adapts to changing room noise
   
    
    #listen for the wake word jarvis in a loop so that the user can say it anytime
    #obtain audio from the microphone
    while True:
        
        r.pause_threshold = 0.5          
        r.dynamic_energy_threshold = True 
       

              
        try:
            with sr.Microphone() as source:
                print("Listening....")
                audio = r.listen(source, timeout=5, phrase_time_limit=3)
            word = r.recognize_google(audio, language="en-IN")
            print(word)

            if word.lower() == "jarvis":
                print("Successfully Recognized")
                speak("Yes, how can I help you sir?")
                

                with sr.Microphone() as source:
                    print("Jarvis Active....")
                    print("Please speak...")
                    speak("Please speak")
                    audio = r.listen(source, timeout=6, phrase_time_limit=10)
                    command = r.recognize_google(audio, language="en-IN")
                    print(f"You said: {command}")

                    processcommand(command)

        except Exception as e:
            print(f"error {e}")





























