import subprocess
import webbrowser
import os
from dspy_brain import decide_action

class SystemController:
    @staticmethod
    def run_applescript(script):
        """Run raw AppleScript command"""
        cmd = f"osascript -e '{script}'"
        subprocess.run(cmd, shell=True)

    @staticmethod
    def set_volume(level):
        """Set volume 0-100 or 'mute'/'max'"""
        if level == "mute":
            script = "set volume output muted true"
        elif level == "unmute":
            script = "set volume output muted false"
        else:
            # osascript volume is usually 0-7 or 0-100 depending on method. 
            # "set volume output volume X" takes 0-100
            try:
                vol = int(level)
                script = f"set volume output volume {vol}"
            except:
                return False
        
        SystemController.run_applescript(script)
        return True

    @staticmethod
    def open_app(app_name):
        """Find and open an app dynamically using mdfind"""
        # Search for .app files with the name
        try:
            cmd = f"mdfind -name '{app_name}.app' -onlyin /Applications -onlyin /System/Applications"
            result = subprocess.check_output(cmd, shell=True).decode().strip().split('\n')
            
            if result and result[0]:
                app_path = result[0].strip()
                subprocess.run(["open", app_path])
                return app_path
            
            # Fallback: Just try `open -a` which works for many registered apps
            subprocess.run(["open", "-a", app_name])
            return app_name
        except Exception as e:
            print(f"Error opening app: {e}")
            return None

    @staticmethod
    def control_media(command):
        """Control media playback using AppleScript system events"""
        cmd_map = {
            "play": "tell application \"System Events\" to key code 44", # Spacebar often works, or explicit media keys
            # Media keys are tricky with simple key codes, but 'key code 44' is space.
            # Better is to use specific media keys if possible, but they require direct hardware codes.
            # Let's try "key code 44" for play/pause (space) if an app is focused? 
            # No, assume global media keys.
            # "tell application 'Music' to play" ? NO, generic is better.
            # actually `tell application "System Events" to key code 44` is space.
            # Let's use specific "tell application 'Music'..." or Spotify if running?
            # Creating a generic 'playpause' script:
        }
        
        script = ""
        if command == "play" or command == "pause":
            # key code 44 is space, but let's try the media key event
            # key code 100 (F8/Play) ?? 
            # Safest generic way on Mac is sending a media key event
            script = "tell application \"System Events\" to key code 100"
        elif command == "next":
            script = "tell application \"System Events\" to key code 101"
        elif command == "previous":
            script = "tell application \"System Events\" to key code 103"
            
        if script:
            SystemController.run_applescript(script)
            return True
        return False

# ... (keep existing SystemController methods)

def ask_groq(question):
    """Ask Groq (Llama3) for a direct answer to speak out"""
    try:
        from groq import Groq
        import os
        
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": f"Answer this in 1-2 sentences for a voice assistant: {question}",
                }
            ],
            model="llama-3.3-70b-versatile",
        )
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq Error: {e}")
        return "I couldn't look that up right now."


def execute_command(cmd, speak):
    try:
        decision = decide_action(cmd)
        
        action = decision.get("action")
        target = decision.get("target")

        print("Decision:", decision)

        # -------- OPEN APP --------
        if action == "open_app":
            app = SystemController.open_app(target)
            if app:
                speak(f"Opening {target}")
            else:
                speak(f"Could not find app {target}")

        # -------- OPEN URL --------
        elif action == "open_url":
            if not target.startswith("http"):
                target = f"https://{target}.com"
            webbrowser.open(target)
            speak("Opening website")

        # -------- SEARCH --------
        elif action == "search":
            webbrowser.open(
                f"https://www.google.com/search?q={target.replace(' ', '+')}"
            )
            speak(f"Searching {target}")
            
        # -------- SYSTEM CONTROL --------
        elif action == "system_control":
            if "volume" in target:
                # Naive parsing
                if "mute" in target:
                    SystemController.set_volume("mute")
                    speak("Muting volume")
                elif "unmute" in target:
                    SystemController.set_volume("unmute")
                    speak("Unmuting volume")
                else:
                    import re
                    nums = re.findall(r'\d+', target)
                    if nums:
                        SystemController.set_volume(nums[0])
                        speak(f"Setting volume to {nums[0]}")
                    else:
                        speak("I didn't understand the volume level")
                        
        # -------- MEDIA CONTROL --------
        elif action == "media_control":
             # target should be play/pause/next
             if "play" in target or "pause" in target:
                 SystemController.control_media("play")
                 speak("Media toggled")
             elif "next" in target:
                 SystemController.control_media("next")
                 speak("Next track")
             elif "previous" in target or "back" in target:
                 SystemController.control_media("previous")
                 speak("Previous track")

        # -------- ANSWER QUESTION --------
        elif action == "answer_question":
            speak("Let me check that...")
            answer = ask_groq(target)
            speak(answer)

        # -------- ERROR HANDLING --------
        elif action == "error":
            speak(target)

        else:
            speak("I understood the command, but cannot execute it yet")

    except Exception as e:
        speak("Sorry, something went wrong")
        print("Execution error:", e)

