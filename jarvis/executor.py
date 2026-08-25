import asyncio
import os
import time
import edge_tts
import pyautogui
import pygame

pygame.mixer.init()

def speak_nepali(text):
    """Generates male-sounding voice feedback using Edge TTS (Sagar Neural)."""
    print(f"\n🤖 JARVIS: {text}")
    filename = "nepali_reply.mp3"
    
    async def _generate_voice():
        # ne-NP-SagarNeural is Microsoft's official male Nepali voice model
        communicate = edge_tts.Communicate(text, "ne-NP-SagarNeural")
        await communicate.save(filename)

    try:
        asyncio.run(_generate_voice())

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        if os.path.exists(filename):
            os.remove(filename)
    except Exception as e:
        print(f"Speech error: {e}")

def execute_dynamic_action(action, app_name=None, query=None, text_to_type=None, hotkeys=None):
    """Universal OS Execution Engine."""
    try:
        # 1. Open Any Application Dynamically
        if action == "open_app" and app_name:
            os.system(f"start {app_name}")

        # 2. Close Any Active Application or Specific App
        elif action == "close_app":
            if app_name:
                os.system(f"taskkill /f /im {app_name}.exe")
            else:
                pyautogui.hotkey('alt', 'f4')

        # 3. Perform Web Search or Open URLs
        elif action == "search_web" and query:
            os.system(f"start chrome https://www.google.com/search?q={query}")

        # 4. Type Text Into Active Application
        elif action == "type_text" and text_to_type:
            time.sleep(0.5)
            pyautogui.write(text_to_type, interval=0.03)

        # 5. Execute Hotkeys / In-App Shortcut Actions
        elif action == "press_hotkeys" and hotkeys:
            time.sleep(0.5)
            pyautogui.hotkey(*hotkeys)

        # 6. Single Key Operation
        elif action == "press_key" and text_to_type:
            pyautogui.press(text_to_type)

    except Exception as e:
        print(f"Execution Error: {e}")