import http.server
import json
import os
import socketserver
import urllib.error
import urllib.request

PORT = int(os.getenv("PORT", "8000"))
A15T_API_URL = os.getenv("A15T_API_URL", "https://api.platform.a15t.com/v1/chat/completions")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "openai/gpt-4o-mini-2024-07-18")
SERVER_A15T_API_KEY = os.getenv("A15T_API_KEY", "").strip()


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/proxy/analyze":
            self.send_error(404, "Not Found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        post_data = self.rfile.read(content_length)

        try:
            client_req = json.loads(post_data)
            api_key = SERVER_A15T_API_KEY or (client_req.get("apiKey") or "").strip()
            if not api_key:
                self._send_json(
                    400,
                    {
                        "error": {
                            "message": "A15T API Key is missing. Set A15T_API_KEY on the server or enter it in the UI."
                        }
                    },
                )
                return

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }
            payload = {
                "model": client_req.get("model", DEFAULT_MODEL),
                "messages": client_req.get("messages", []),
                "temperature": client_req.get("temperature", 0.7),
            }

            req = urllib.request.Request(
                A15T_API_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )

            print(f"Sending request to: {A15T_API_URL}")
            with urllib.request.urlopen(req) as response:
                response_data = response.read()
                self._send_raw_json(200, response_data)

        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8")
            print(f"HTTP Error {e.code}: {e.reason}")
            print(f"Body: {err_body}")
            self._send_raw_json(e.code, err_body.encode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": {"message": "Invalid JSON request body."}})
        except Exception as e:
            print(f"General Error: {str(e)}")
            self._send_json(500, {"error": {"message": str(e)}})

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _send_raw_json(self, status_code, body):
        self.send_response(status_code)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status_code, payload):
        self._send_raw_json(status_code, json.dumps(payload).encode("utf-8"))


class ThreadedHTTPServer(socketserver.ThreadingTCPServer):
    daemon_threads = True


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"Starting server at http://localhost:{PORT}")
    print("Open your browser and navigate to this URL to use the app.")
    print("Press Ctrl+C to stop.")

    try:
        with ThreadedHTTPServer(("", PORT), ProxyHandler) as httpd:
            httpd.serve_forever()
    except OSError as e:
        print(f"Failed to start server on port {PORT}: {e}")
        print("Another process may already be using this port. Stop the existing server and try again.")


if __name__ == "__main__":
    main()
