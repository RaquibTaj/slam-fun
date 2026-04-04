import asyncio
import websockets
import cv2
import numpy as np
import pygame
import json
import datetime
import ollama
import os
import pyttsx3
import threading
import sounddevice as sd
import soundfile as sf
from kokoro_onnx import Kokoro


# Paramters
MODEL = "qwen3.5:2b"
PROMPT = "Describe what you see in this image briefly. Do not use more than 20 words."
OUTPUT_DIR = "image"

# Initialize Pygame for Xbox Controller
pygame.init()
pygame.joystick.init()

kokoro = Kokoro("kokoro-v1.0.onnx", "voices.bin") 

def speak_high_quality(text):
    print("🎙️ Generating high-quality speech...")
    try:
        # Generate audio data (samples) and sample rate
        samples, sample_rate = kokoro.create(
            text, 
            voice="af_bella", 
            speed=1.0, 
            lang="en-us"
        )
        
        # Play the audio through your PC speakers
        sd.play(samples, sample_rate)
        sd.wait() # Wait for speech to finish
    except Exception as e:
        print(f"TTS Error: {e}")

def run_ollama_analysis(image_path):
    print(f"🧠 AI is analyzing {image_path}...")
    try:
        with open(image_path, 'rb') as file:
            response = ollama.chat(
                model=MODEL,
                messages=[
                  {
                    'role': 'user',
                    'content': PROMPT,
                    'images': [file.read()],
                  },
                ]
            )
        print("\n--- 🤖 AI ANALYSIS ---")
        result = response['message']['content']
        print(result)
        #print(response['message']['content'])
        print("----------------------\n")
        threading.Thread(target=speak_high_quality, args=(result,), daemon=True).start()
    except Exception as e:
        print(f"AI Error: {e}")

async def handle_connection(websocket):
    print("Client (Pi) connected!")

    joystick = None
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
        print(f"Gamepad detected: {joystick.get_name()}")
    
    # Track previous command to avoid spamming serial (optional, but good practice)
    last_command = None

    try:
        while True:
            # 1. RECEIVE & SHOW VIDEO
            data = await websocket.recv()
            nparr = np.frombuffer(data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if frame is not None:
                cv2.imshow("Pi Stream", frame)
                cv2.waitKey(1)

            # 2. PROCESS INPUTS
            pygame.event.pump()
            
            command = "X" # Default to Stop
            take_screenshot = False

            if joystick:
                # --- D-PAD MAPPING (Hat 0) ---
                # get_hat(0) returns tuple (x, y). x/y are -1, 0, or 1
                hat = joystick.get_hat(0)
                
                if hat[1] == 1:    # Up
                    command = "W"
                elif hat[1] == -1: # Down
                    command = "S"
                elif hat[0] == -1: # Left
                    command = "A"
                elif hat[0] == 1:  # Right
                    command = "D"
                
                # --- SCREENSHOT (Right Bumper is usually Button 5) ---
                # Check your controller specific mapping if this doesn't work
                if joystick.get_button(5): 
                    take_screenshot = True

            # 3. HANDLE ACTIONS
            if take_screenshot and frame is not None:
                #filename = f"screenshot_{datetime.datetime.now().strftime('%H%M%S')}.jpg"
                timestamp = datetime.datetime.now().strftime('%H%M%S')
                filename = f"capture_{timestamp}.jpg"
                filepath = os.path.join(OUTPUT_DIR, filename)
                cv2.imwrite(filepath, frame)
                print(f"📸 Saved {filepath}")
                run_ollama_analysis(filepath)
                print("Running Ollama analysis...")
                print("########################################\n")

            # Only send if command changed (reduces traffic) or send every time 
            # Sending every time is safer for serial "keep-alive" logic
            msg = json.dumps({"cmd": command})
            await websocket.send(msg)
            
            if command != last_command:
                print(f"Sent: {command}")
                last_command = command

    except websockets.exceptions.ConnectionClosed:
        print("Client disconnected")
    finally:
        cv2.destroyAllWindows()

async def main():
    async with websockets.serve(handle_connection, "0.0.0.0", 8765):
        print("Server listening on 0.0.0.0:8765...")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())