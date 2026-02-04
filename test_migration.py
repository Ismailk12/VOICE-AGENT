from commands import execute_command
from dspy_brain import decide_action
import os

def mock_speak(text):
    print(f"JARVIS: {text}")

# Clear cache to ensure we hit the API
if os.path.exists("brain_cache.json"):
    os.remove("brain_cache.json")

print("--- TEST 1: Brain Decision (Groq+DSPy) ---")
# "Open YouTube" -> should return open_url action
try:
    execute_command("open youtube", mock_speak)
except Exception as e:
    print(f"Test 1 Failed: {e}")

print("\n--- TEST 2: Direct Q&A (Groq Client) ---")
# "Ask Gemini..." (mapped to ask_groq now)
try:
    execute_command("ask gemini what is the fastest animal", mock_speak)
except Exception as e:
    print(f"Test 2 Failed: {e}")
