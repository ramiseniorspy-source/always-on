import google.generativeai as genai
api_key = 'AIzaSyApG4GOBz5CRSV3yPOWX1oP42wnxt7ax24'
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')
try:
    response = model.generate_content('Are you ready, Jarvis?')
    print(f'Gemini Response: {response.text}')
    print('API Key test: SUCCESS')
except Exception as e:
    print(f'API Key test: FAILED - {e}')
