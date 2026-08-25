import os
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import wave
import pyaudio
import numpy as np
import openwakeword
from openwakeword.model import Model
from faster_whisper import WhisperModel
from brain import process_nepali_command

# Initialize Multilingual Whisper Engine
print("⚡ Loading Speech Recognition Engine...")
stt_model = WhisperModel("base", device="cpu", compute_type="int8")

def record_audio(filename="user_command.wav", record_seconds=5):
    """Records audio clip from microphone."""
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    CHUNK = 1024

    audio = pyaudio.PyAudio()
    print("\n🔴 [RECORDING] म सुन्दैछु, भन्नुहोस्...")

    stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
    frames = []

    for _ in range(0, int(RATE / CHUNK * record_seconds)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)

    print("⏹️ [PROCESSING] आवाज सुन्दैछ...")

    stream.stop_stream()
    stream.close()
    audio.terminate()

    wf = wave.open(filename, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(audio.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()

def transcribe_audio_nepali(filename="user_command.wav"):
    """Transcribes audio with vocabulary prompt guidance to boost Nepali accuracy."""
    nepali_prompt = (
        "नेपाली कुराकानी: क्रोम खोल, नोटप्याड खोल, क्याल्कुलेटर खोल, "
        "इन्टरनेटमा खोज, खोजी गर, हे जरभिस, कस्तो छ, के गर्दै छौ।"
    )
    
    segments, info = stt_model.transcribe(
        filename, 
        language="ne", 
        initial_prompt=nepali_prompt,
        beam_size=5
    )
    text = "".join([segment.text for segment in segments]).strip()
    return text

def start_jarvis_listener():
    openwakeword.utils.download_models()
    
    WAKE_WORD = "hey_jarvis"
    oww_model = Model(wakeword_models=[WAKE_WORD], inference_framework="onnx")

    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    CHUNK = 1280

    audio = pyaudio.PyAudio()
    mic_stream = audio.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

    print(f"\n[READY] Jarvis Ready! Say 'HEY JARVIS' in Nepali or English.")
    print("---------------------------------------------------------")

    try:
        while True:
            raw_audio = mic_stream.read(CHUNK, exception_on_overflow=False)
            audio_data = np.frombuffer(raw_audio, dtype=np.int16)

            prediction = oww_model.predict(audio_data)
            score = prediction.get(WAKE_WORD, 0)

            if score >= 0.05:
                print(f"\n⚡ [WAKE WORD DETECTED]")
                oww_model.reset()

                # Step 1: Record Voice
                record_audio("user_command.wav", record_seconds=5)
                
                # Step 2: Transcribe in Nepali
                user_text = transcribe_audio_nepali("user_command.wav")
                print(f"\n🗣️ YOU SAID: \"{user_text}\"")

                # Step 3: Process via Gemini AI Agent
                process_nepali_command(user_text)

                print("---------------------------------------------------------")
                print("[READY] Listening...")

    except KeyboardInterrupt:
        print("\nStopping Jarvis...")
        mic_stream.stop_stream()
        mic_stream.close()
        audio.terminate()

if __name__ == "__main__":
    start_jarvis_listener()