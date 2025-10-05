#!/usr/bin/env python3
import http.server
import socketserver
import json
import urllib.parse
import os
import random
import time
from datetime import datetime

class SimpleTestHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        self.send_cors_headers()
        
        if self.path == '/capabilities':
            self.send_json_response(200, {
                'name': 'Test A2A Agent',
                'description': 'A simple test agent for A2A protocol',
                'skills': ['data-processing', 'analytics', 'reporting'],
                'version': '1.0.0'
            })
        elif self.path == '/skills':
            self.send_json_response(200, {
                'skills': ['data-processing', 'analytics', 'reporting', 'integration']
            })
        else:
            self.send_json_response(404, {'error': 'Not found'})

    def do_POST(self):
        """Handle POST requests"""
        self.send_cors_headers()
        
        if self.path == '/chat':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                message = data.get('message', '')
                print(f"Received chat message: {message}")
                
                # Simulate processing time
                time.sleep(random.uniform(0.5, 1.5))
                
                # Generate a response
                responses = [
                    f"I received your message: '{message}'. How can I help you further?",
                    f"Thank you for your message. I'm processing: '{message}'",
                    f"Message received and understood: '{message}'. What would you like me to do?",
                    f"I've analyzed your request: '{message}'. Here's my response.",
                    f"Processing your message: '{message}'. Please wait for results."
                ]
                
                response_text = random.choice(responses)
                
                self.send_json_response(200, {
                    'response': response_text,
                    'timestamp': datetime.now().isoformat(),
                    'messageId': f"msg_{random.randint(1000, 9999)}"
                })
                
            except Exception as e:
                print(f"Error handling chat: {e}")
                self.send_json_response(500, {'error': str(e)})
        else:
            self.send_json_response(404, {'error': 'Not found'})

    def send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def send_json_response(self, status_code, data):
        """Send JSON response"""
        json_data = json.dumps(data, indent=2)
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(json_data.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(json_data.encode('utf-8'))

    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def main():
    PORT = int(os.environ.get('PORT', 8082))
    
    with socketserver.TCPServer(("", PORT), SimpleTestHandler) as httpd:
        print(f"Simple Test Server running on http://localhost:{PORT}")
        print("Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

if __name__ == "__main__":
    main()