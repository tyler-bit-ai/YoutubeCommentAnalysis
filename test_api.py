
import json
import os
import urllib.error
import urllib.request

API_KEY = os.getenv("A15T_API_KEY", "").strip()
URL = os.getenv("A15T_API_URL", "https://api.platform.a15t.com/v1/chat/completions")

if not API_KEY:
    raise SystemExit("Set A15T_API_KEY before running this test.")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

payload = {
    "model": "openai/gpt-4o-mini-2024-07-18",
    "messages": [{"role": "user", "content": "Hello, are you working?"}],
    "temperature": 0.7
}

req = urllib.request.Request(
    URL, 
    data=json.dumps(payload).encode('utf-8'), 
    headers=headers, 
    method='POST'
)

print(f"Sending request to {URL}...")
try:
    with urllib.request.urlopen(req) as response:
        print(f"Status: {response.status}")
        print("Headers:")
        for k, v in response.getheaders():
            print(f"{k}: {v}")
        print("\nBody:")
        print(response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTP Error {e.code}: {e.reason}")
    print(e.read().decode('utf-8'))
except Exception as e:
    print(f"Error: {e}")
