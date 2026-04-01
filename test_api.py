import urllib.request
import json
import urllib.error
import os

URL = "https://api.platform.a15t.com/v1/chat/completions"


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
API_KEY = os.environ.get("A15T_API_KEY", "").strip()

if not API_KEY:
    raise RuntimeError("A15T_API_KEY가 .env 또는 환경변수에 설정되어 있어야 합니다.")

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
