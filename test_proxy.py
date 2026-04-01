import urllib.request
import json
import urllib.error
import time
import os

URL = "http://localhost:8000/api/proxy/analyze"


def load_env_file():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    if not os.path.exists(env_path):
        return

    with open(env_path, 'r', encoding='utf-8') as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            os.environ.setdefault(key.strip(), value.strip())


load_env_file()

payload = {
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
