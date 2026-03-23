
import json
import os
import time
import urllib.error
import urllib.request

URL = "http://localhost:8000/api/proxy/analyze"
API_KEY = os.getenv("A15T_API_KEY", "").strip()

if not API_KEY:
    raise SystemExit("Set A15T_API_KEY before running this test.")

payload = {
    "apiKey": API_KEY,
    "model": "openai/gpt-4o-mini-2024-07-18",
    "messages": [{"role": "user", "content": "Hello via proxy"}],
    "temperature": 0.7
}

print(f"Testing Proxy at {URL}...")

def test():
    req = urllib.request.Request(
        URL, 
        data=json.dumps(payload).encode('utf-8'), 
        headers={"Content-Type": "application/json"}, 
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Status: {response.status}")
            print(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}")
        print(e.read().decode('utf-8'))
    except Exception as e:
        print(f"Error: {e}")

# Wait a bit for server to start
time.sleep(2)
test()
