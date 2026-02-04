from commands import execute_command

def mock_speak(text):
    print(f"JARVIS: {text}")

print("--- TEST 1: Open Calculator (Dynamic App) ---")
execute_command("open calculator", mock_speak)

print("\n--- TEST 2: Set Volume (System Control) ---")
execute_command("set volume to 50", mock_speak)

print("\n--- TEST 3: Mute Volume ---")
execute_command("mute sound", mock_speak)

print("\n--- TEST 4: Existing Search ---")
execute_command("search for python dspy", mock_speak)
