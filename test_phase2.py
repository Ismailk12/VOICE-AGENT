from commands import execute_command

def mock_speak(text):
    print(f"JARVIS: {text}")

print("--- TEST 1: Direct Question (Smart Search) ---")
execute_command("ask gemini who is the ceo of google", mock_speak)

print("\n--- TEST 2: Media Control (Play) ---")
execute_command("play music", mock_speak)

print("\n--- TEST 3: Media Control (Next) ---")
execute_command("next song", mock_speak)
