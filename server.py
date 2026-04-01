import http.server
import json
import os
import socketserver
import urllib.error
import urllib.parse
import urllib.request

PORT = 8000
A15T_API_URL = "https://api.platform.a15t.com/v1/chat/completions"
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_env_file():
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def get_required_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def send_json(handler, status_code, payload):
    handler.send_response(status_code)
    handler.send_header("Content-type", "application/json")
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.end_headers()
    handler.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))


load_env_file()


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/config":
            send_json(self, 200, {
                "youtubeConfigured": bool(os.environ.get("YOUTUBE_API_KEY", "").strip()),
                "a15tConfigured": bool(os.environ.get("A15T_API_KEY", "").strip())
            })
            return

        if self.path.startswith("/api/youtube/"):
            try:
                youtube_api_key = get_required_env("YOUTUBE_API_KEY")
                parsed_url = urllib.parse.urlparse(self.path)
                endpoint = parsed_url.path.replace("/api/youtube/", "", 1).strip("/")
                allowed_endpoints = {"search", "videos", "channels", "commentThreads", "comments"}
                if endpoint not in allowed_endpoints:
                    self.send_error(404, "Not Found")
                    return

                query_params = urllib.parse.parse_qs(parsed_url.query, keep_blank_values=True)
                query_params["key"] = [youtube_api_key]
                upstream_query = urllib.parse.urlencode(query_params, doseq=True)
                upstream_url = f"{YOUTUBE_API_BASE}/{endpoint}?{upstream_query}"

                with urllib.request.urlopen(upstream_url) as response:
                    response_data = response.read()
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(response_data)
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8")
                try:
                    parsed = json.loads(err_body)
                except json.JSONDecodeError:
                    parsed = {"error": {"message": err_body}}
                send_json(self, e.code, parsed)
            except Exception as e:
                send_json(self, 500, {"error": {"message": str(e)}})
            return

        super().do_GET()

    def do_POST(self):
        if self.path == "/api/proxy/analyze":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)

            try:
                client_req = json.loads(post_data)
                api_key = get_required_env("A15T_API_KEY")

                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }

                payload = {
                    "model": client_req.get("model", "openai/gpt-4o-mini-2024-07-18"),
                    "messages": client_req.get("messages", []),
                    "temperature": client_req.get("temperature", 0.7)
                }

                req = urllib.request.Request(
                    A15T_API_URL,
                    data=json.dumps(payload).encode("utf-8"),
                    headers=headers,
                    method="POST"
                )

                print(f"Sending request to: {A15T_API_URL}")

                with urllib.request.urlopen(req) as response:
                    response_data = response.read()
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(response_data)

            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8")
                print(f"HTTP Error {e.code}: {e.reason}")
                print(f"Body: {err_body}")
                try:
                    parsed = json.loads(err_body)
                except json.JSONDecodeError:
                    parsed = {"error": {"message": err_body}}
                send_json(self, e.code, parsed)
            except Exception as e:
                print(f"General Error: {str(e)}")
                send_json(self, 500, {"error": {"message": str(e)}})
        else:
            self.send_error(404, "Not Found")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


print(f"Starting server at http://localhost:{PORT}")
print("Open your browser and navigate to this URL to use the app.")
print("Press Ctrl+C to stop.")

os.chdir(BASE_DIR)


class ThreadedHTTPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


with ThreadedHTTPServer(("", PORT), ProxyHandler) as httpd:
    httpd.serve_forever()
