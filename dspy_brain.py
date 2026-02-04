import dspy
import os
from dotenv import load_dotenv

# ================= ENV =================
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not found in .env")

# ================= GROQ =================
# Use Llama3-70b or 8b via Groq using dspy.LM (LiteLLM backend)
lm = dspy.LM(model='groq/llama-3.3-70b-versatile', api_key=GROQ_API_KEY)

# Register Groq inside DSPy
dspy.settings.configure(lm=lm)


# ================= DSPy SCHEMA =================
class CommandToAction(dspy.Signature):
    """
    Convert a user command into a structured action.

    STRICT FORMAT:
    action: open_app | open_url | search | system_control | media_control | answer_question
    target: string

    INSTRUCTIONS:
    You MUST return exactly TWO fields.
    action: one of open_app, open_url, search, system_control, media_control, answer_question
    target: app name, website, search query, control detail, or the question itself
    
    IMPORTANT RULES:
    1. If the user asks to open a specific WEBSITE (YouTube, Google, Reddit, GitHub), use 'open_url'.
    2. If the user asks to open an INSTALLED APP (Spotify, Calculator, Terminal), use 'open_app'.
    3. If unsure, default to 'search' or 'open_url'.
    
    No explanations. No extra text.
    """

    command = dspy.InputField()
    action = dspy.OutputField()
    target = dspy.OutputField()


# ================= DSPy PROGRAM =================
class DecisionBrain(dspy.Module):
    def __init__(self):
        super().__init__()
        self.predict = dspy.Predict(CommandToAction)

    def forward(self, command):
        return self.predict(command=command)


# ================= PUBLIC API =================
import json
import os

CACHE_FILE = "brain_cache.json"
_brain = DecisionBrain()

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_cache(cache):
    try:
        with open(CACHE_FILE, "w") as f:
            json.dump(cache, f)
    except:
        pass

def decide_action(command: str) -> dict:
    command_lower = command.strip().lower()
    cache = load_cache()
    
    # 1. Check Cache
    if command_lower in cache:
        print(f"DEBUG: Cache hit for '{command_lower}'")
        return cache[command_lower]

    try:
        # 2. Call AI
        result = _brain(command=command)
        parsed_result = {
            "action": result.action.strip().lower(),
            "target": result.target.strip().lower()
        }
        
        # 3. Save to Cache
        cache[command_lower] = parsed_result
        save_cache(cache)
        
        return parsed_result
        
    except Exception as e:
        error_str = str(e)
        if "429" in error_str or "Quota exceeded" in error_str:
            print("DEBUG: API Quota Exceeded")
            # Return a special error action that commands.py can speak
            return {"action": "error", "target": "I'm out of thinking juice (Rate Limit). Please wait a minute."}
        raise e

