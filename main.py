import speech_recognition as sr
import pyttsx3
import sys
import argparse
from commands import execute_command

# ----------------- SETUP -----------------
engine = pyttsx3.init()
r = sr.Recognizer()

WAKE_WORD = "hey jarvis"

# ----------------- UTILS -----------------
def speak(text):
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

def listen():
    with sr.Microphone() as source:
        # Only adjust for noise once to save time in loop? 
        # Better to do it periodically or once at start.
        # r.adjust_for_ambient_noise(source, duration=0.5) 
        print("Listening...", end="\r", flush=True)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=5)
            text = r.recognize_google(audio).lower()
            print(f"Heard: {text}          ") # Clear line
            return text
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            pass
        except Exception as e:
            print(f"\nError: {e}")
            
        return None

# ----------------- MODES -----------------

def voice_loop():
    print("\n--- VOICE MODE STARTED ---")
    print(f"Say '{WAKE_WORD}' to wake me up.")
    print("Press Ctrl+C to exit.\n")
    
    # Calibration
    with sr.Microphone() as source:
        print("Calibrating microphone... please wait.")
        r.adjust_for_ambient_noise(source, duration=1)
        print("Ready!")

    while True:
        command = listen()
        if not command:
            continue

        if WAKE_WORD in command:
            speak("Yes?")
            
            # Listen for specific task
            task = listen()
            
            if not task:
                speak("I didn't catch that.")
                continue

            if "exit" in task or "stop" in task:
                speak("Goodbye")
                break

            execute_command(task, speak)

def text_loop():
    print("\n--- TEXT MODE SELECTED ---")
    print("Type commands below. Type 'exit' to quit.\n")
    
    while True:
        try:
            text_cmd = input("You: ").strip().lower()
        except EOFError:
            break

        if not text_cmd:
            continue
            
        if text_cmd == "exit":
            speak("Goodbye")
            break

        execute_command(text_cmd, speak)


# ----------------- MAIN -----------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Voice Agent (Jarvis)")
    parser.add_argument("--text", action="store_true", help="Run in Text Mode (Silent)")
    args = parser.parse_args()

    try:
        if args.text:
            text_loop()
        else:
            voice_loop()
    except KeyboardInterrupt:
        print("\nExiting...")
