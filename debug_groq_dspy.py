from dspy_brain import decide_action
import traceback

try:
    print("Testing decide_action with Groq...")
    result = decide_action("open youtube")
    print("Result:", result)
except Exception:
    traceback.print_exc()
