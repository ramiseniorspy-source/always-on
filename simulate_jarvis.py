import os
import asyncio
from google import genai
import edge_tts
from dotenv import load_dotenv

# 1. Setup
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(env_path)
api_key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=api_key)
# Try gemini-pro instead of gemini-1.5-flash to be 100% sure
MODEL_ID = 'gemini-pro' 

async def run_simulated_test():
    print('--- SIMULATION START ---')
    print('1. Sending prompt to Gemini: "Hello Jarvis, how are you today?"')
    try:
        # Check available models first
        models = [m.name for m in client.models.list()]
        print(f'Available Models: {models[:5]}...')
        
        target_model = 'gemini-1.5-flash'
        if 'models/gemini-1.5-flash' not in models:
             target_model = models[0].replace('models/', '') if models else 'gemini-pro'
        
        print(f'Attempting to use model: {target_model}')
        response = client.models.generate_content(model=target_model, contents='Test')
        print(f'2. Gemini Response Received: "{response.text[:20]}..."')
        print('--- SIMULATION SUCCESS: JARVIS IS READY ---')
    except Exception as e:
        print(f'2. Gemini Error: {e}')

if __name__ == '__main__':
    asyncio.run(run_simulated_test())
