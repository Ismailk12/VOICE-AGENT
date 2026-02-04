from commands import execute_command
from dspy_brain import decide_action
import os

# Clear cache first to test fresh run
if os.path.exists("brain_cache.json"):
    os.remove("brain_cache.json")

def mock_speak(text):
    print(f"JARVIS: {text}")

print("--- TEST 1: First Call (Should hit API) ---")
execute_command("open calculator", mock_speak)

print("\n--- TEST 2: Second Call (Should hit CACHE) ---")
execute_command("open calculator", mock_speak)

print("\n--- TEST 3: Error Handling (Simulated) ---")
# functionality test only - actual 429 simulation hard without mocking
print("To test handling, we rely on the logic in dspy_brain.py which catches 'Quota exceeded' exceptions.")
