import os
import asyncio
from google import genai
import edge_tts
from dotenv import load_dotenv
import openwakeword
from openwakeword.model import Model

# 1. Test .env loading
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(env_path)
api_key = os.getenv('GEMINI_API_KEY')
print(f'[1/4] API Key loaded: {"YES" if api_key else "NO"}')

# 2. Test Gemini Client
try:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model='gemini-1.5-flash', contents='Test')
    print(f'[2/4] Gemini API: SUCCESS (Response: {response.text[:10]}...)')
except Exception as e:
    print(f'[2/4] Gemini API: FAILED - {e}')

# 3. Test edge-tts (Speech Generation)
async def test_tts():
    try:
        communicate = edge_tts.Communicate('Test', 'en-GB-RyanNeural')
        await communicate.save('test_audio.mp3')
        if os.path.exists('test_audio.mp3'):
            print('[3/4] edge-tts: SUCCESS')
            os.remove('test_audio.mp3')
    except Exception as e:
        print(f'[3/4] edge-tts: FAILED - {e}')

asyncio.run(test_tts())

# 4. Test openwakeword
try:
    oww_model = Model(wakeword_models=['hey_jarvis'])
    print('[4/4] openwakeword: SUCCESS')
except Exception as e:
    print(f'[4/4] openwakeword: FAILED - {e}')

print('\nVerification Complete.')
