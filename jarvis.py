import os
import asyncio
import time
import pygame
import speech_recognition as sr
from google import genai
import edge_tts
from dotenv import load_dotenv

# Setup Environment
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(env_path)
api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)
MODEL_ID = 'gemini-2.0-flash'

# Constants
WAKE_WORD = 'jarvis'
VOICE = 'en-GB-RyanNeural'
TEMP_AUDIO = 'response.mp3'

# Initialize Pygame
pygame.mixer.init()

def play_audio(file_path):
    if not os.path.exists(file_path): return
    print(f'-- DEBUG: Playing {file_path}')
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

async def generate_speech(text, output_file):
    print(f'-- DEBUG: Generating speech: "{text[:30]}..."')
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_file)

def get_gemini_response(prompt, chat_session):
    print('-- DEBUG: Sending to Gemini...')
    response = chat_session.send_message(prompt)
    return response.text

def listen_and_transcribe(timeout=10, phrase_limit=10):
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    with sr.Microphone() as source:
        print('Listening...')
        r.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
            print('-- DEBUG: Transcribing...')
            text = r.recognize_google(audio)
            print(f'You said: {text}')
            return text
        except sr.WaitTimeoutError:
            print('-- DEBUG: Listen timed out.')
            return None
        except sr.UnknownValueError:
            print('-- DEBUG: Could not understand audio.')
            return None
        except Exception as e:
            print(f'-- DEBUG: Error: {e}')
            return None

async def speak(text):
    await generate_speech(text, TEMP_AUDIO)
    play_audio(TEMP_AUDIO)

def main():
    print('Jarvis is now Dormant. Say "Jarvis" to wake me up.')
    chat_session = client.chats.create(model=MODEL_ID)
    
    while True:
        # STATE 1: Dormant (Waiting for Wake Word)
        user_text = listen_and_transcribe(timeout=None) # Wait indefinitely for wake word
        
        if user_text and WAKE_WORD in user_text.lower():
            print('\nWake word detected!')
            
            # STATE 2: Active (Continuous Listening)
            continuous_mode = True
            
            # Check if command was included with wake word
            if len(user_text.split()) > 1:
                command = user_text.lower().replace(WAKE_WORD, '').strip()
            else:
                # Verbal confirmation that he's listening
                asyncio.run(speak("Yes, sir?"))
                command = listen_and_transcribe()
            
            while continuous_mode:
                if not command:
                    print('No command detected, returning to Dormant.')
                    continuous_mode = False
                    break
                
                # Check for dismissal
                if any(word in command.lower() for word in ['thank you', 'that is all', 'go to sleep', 'goodbye']):
                    asyncio.run(speak("Goodbye, sir. I'll be here if you need me."))
                    continuous_mode = False
                    print('Jarvis is now Dormant.')
                    break
                
                # STATE 3: Thinking/Speaking
                try:
                    response_text = get_gemini_response(command, chat_session)
                    print(f'Jarvis: {response_text}')
                    asyncio.run(speak(response_text))
                    
                    # Listen for follow-up
                    print('Waiting for follow-up...')
                    command = listen_and_transcribe()
                except Exception as e:
                    print(f'Gemini Error: {e}')
                    continuous_mode = False

if __name__ == '__main__':
    main()
