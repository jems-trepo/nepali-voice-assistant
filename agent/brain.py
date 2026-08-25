import json
import os
from dotenv import load_dotenv
from google import genai
from executor import speak_nepali, execute_dynamic_action

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from your .env file!")

client = genai.Client(api_key=api_key)

SYSTEM_PROMPT = """
You are Jarvis, an autonomous Windows PC operating system assistant. 
Your job is to translate spoken user commands (in Nepali or English) into precise execution steps.

You can perform multi-step actions or single OS commands. 
Return ONLY a valid JSON array of objects, where each object represents an execution step:

Available Action Schemas:
1. Open Any App: {"action": "open_app", "app_name": "executable or app name (e.g., chrome, msedge, vlc, spotify, notepad, winword, excel)"}
2. Close App: {"action": "close_app", "app_name": "process name or null for active window"}
3. Web Search: {"action": "search_web", "query": "search text or URL"}
4. Type Text: {"action": "type_text", "text_to_type": "content to type inside active window"}
5. Hotkeys/Shortcuts: {"action": "press_hotkeys", "hotkeys": ["ctrl", "n"]} (or alt+f4, ctrl+s, etc.)
6. Single Key: {"action": "press_key", "text_to_type": "enter | tab | space | backspace"}

Also include a top-level reply key in the FIRST step: "reply_nepali": "Brief spoken response in Nepali".

Example 1: "नोटप्याड खोलेर मेरो नाम लेख"
[
  {"action": "open_app", "app_name": "notepad", "reply_nepali": "हस, नोटप्याड खोलेर लेख्दैछु।"},
  {"action": "type_text", "text_to_type": "Alex"}
]

Example 2: "यो एप बन्द गर"
[
  {"action": "close_app", "app_name": null, "reply_nepali": "हस, यो विन्डो बन्द गर्दैछु।"}
]

Example 3: "क्रोम बन्द गर"
[
  {"action": "close_app", "app_name": "chrome", "reply_nepali": "गुगल क्रोम बन्द गरियो।"}
]
"""

def process_nepali_command(raw_nepali_text):
    """Processes open-ended user commands into dynamic OS actions via Gemini."""
    if not raw_nepali_text.strip():
        speak_nepali("मैले केही सुनिन, कृपया फेरि भन्नुहोस्।")
        return

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{SYSTEM_PROMPT}\nUser Command: {raw_nepali_text}",
            config={"response_mime_type": "application/json"}
        )

        steps = json.loads(response.text)
        
        # 1. Speak initial acknowledgment if present
        if isinstance(steps, list) and len(steps) > 0:
            first_reply = steps[0].get("reply_nepali", "हुन्छ हजुर।")
            speak_nepali(first_reply)

            # 2. Sequentially execute every action step returned by Gemini
            for step in steps:
                execute_dynamic_action(
                    action=step.get("action"),
                    app_name=step.get("app_name"),
                    query=step.get("query"),
                    text_to_type=step.get("text_to_type"),
                    hotkeys=step.get("hotkeys")
                )

    except Exception as e:
        print(f"Brain Execution Error: {e}")
        speak_nepali("माफ गर्नुहोला, यो कार्य पुरा गर्न सकिएन।")
