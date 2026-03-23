import http.server
import socketserver
import json
import urllib.request
import urllib.error
import os

PORT = 8000
A15T_API_URL = "https://api.platform.a15t.com/v1/chat/completions"

class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/proxy/analyze':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                # Parse the client request
                client_req = json.loads(post_data)
                
                # Check for API Key in the request (sent from frontend)
                api_key = client_req.get('apiKey')
                
                # Forward request to A15T
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }
                
                payload = {
                    "model": client_req.get('model', 'openai/gpt-4o-mini-2024-07-18'),
                    "messages": client_req.get('messages', []),
                    "temperature": client_req.get('temperature', 0.7)
                }
                
                req = urllib.request.Request(
                    A15T_API_URL, 
                    data=json.dumps(payload).encode('utf-8'), 
                    headers=headers, 
                    method='POST'
                )
                
                print(f"Sending request to: {A15T_API_URL}")
                
                with urllib.request.urlopen(req) as response:
                    response_data = response.read()
                    # print(f"Success: {response.status}")

                    
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(response_data)
                    
            except urllib.error.HTTPError as e:
                err_body = e.read().decode('utf-8')
                print(f"HTTP Error {e.code}: {e.reason}")
                print(f"Body: {err_body}")
                
                self.send_response(e.code)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(err_body.encode('utf-8'))
            except Exception as e:
                print(f"General Error: {str(e)}")
                self.send_response(500)
                self.send_header('Content-type', 'text/plain')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(str(e).encode('utf-8'))
        else:
            self.send_error(404, "Not Found")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

print(f"Starting server at http://localhost:{PORT}")
print("Open your browser and navigate to this URL to use the app.")
print("Press Ctrl+C to stop.")

# Change directory to the script's directory ensures index.html is found
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class ThreadedHTTPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

print(f"Starting server at http://localhost:{PORT}")
print("Open your browser and navigate to this URL to use the app.")
print("Press Ctrl+C to stop.")

with ThreadedHTTPServer(("", PORT), ProxyHandler) as httpd:
    httpd.serve_forever()
