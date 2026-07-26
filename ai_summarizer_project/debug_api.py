"""
Quick debug script — run this separately to see the EXACT error OpenAI sends back.
This bypasses Django so you can isolate whether the problem is the API key/billing,
not the Django project.
"""

import os
import requests
from decouple import config

API_KEY = config("GROQ_API_KEY", default=None)

if not API_KEY:
    print("No API key found. Check your .env file.")
    exit()

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}
payload = {
    "model": "llama-3.3-70b-versatile",
    "messages": [{"role": "user", "content": "Say hello in 3 words"}],
    "max_tokens": 20,
}

response = requests.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers=headers,
    json=payload,
    timeout=15,
)

print("Status Code:", response.status_code)
print("Full Response:", response.text)
