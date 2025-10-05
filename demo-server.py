#!/usr/bin/env python3
import http.server
import socketserver
import json
import urllib.parse
import os
import mimetypes
import random
import time
from datetime import datetime
from urllib.parse import urlparse

class A2AClientHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)

        self.send_cors_headers()

        if path == '/' or path == '/index.html':
            self.serve_file('src/main/resources/web/index.html', 'text/html')
        elif path.startswith('/assets/'):
            file_path = f'src/main/resources/web{path}'
            content_type = self.get_content_type(file_path)
            self.serve_file(file_path, content_type)
        elif path == '/api/skills':
            self.handle_skills(query)
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        self.send_cors_headers()

        if path == '/api/onboard':
            self.handle_onboard()
        elif path == '/api/chat':
            self.handle_chat()
        else:
            self.send_error(404, "Not Found")

    def send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def serve_file(self, file_path, content_type):
        """Serve a static file"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, "File not found")

    def get_content_type(self, file_path):
        """Get content type based on file extension"""
        content_type, _ = mimetypes.guess_type(file_path)
        if content_type is None:
            if file_path.endswith('.css'):
                return 'text/css'
            elif file_path.endswith('.js'):
                return 'application/javascript'
            else:
                return 'text/plain'
        return content_type

    def handle_onboard(self):
        """Handle agent onboarding"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            agent_url = data.get('url')
            if not agent_url:
                self.send_json_response(400, {
                    'success': False,
                    'error': 'URL is required'
                })
                return

            print(f"Attempting to onboard agent: {agent_url}")

            # Simulate onboarding process
            try:
                parsed_url = urlparse(agent_url)
                hostname = parsed_url.hostname or 'unknown'
                
                mock_agent = {
                    'id': self.generate_id(),
                    'url': agent_url,
                    'name': f'Agent at {hostname}',
                    'description': 'A2A compliant agent providing various services',
                    'skills': ['data-processing', 'analytics', 'reporting'],
                    'capabilities': {
                        'name': f'Agent at {hostname}',
                        'description': 'A2A compliant agent providing various services',
                        'skills': ['data-processing', 'analytics', 'reporting'],
                        'version': '1.0.0'
                    },
                    'onboardedAt': datetime.now().isoformat()
                }

                self.send_json_response(200, {
                    'success': True,
                    'agent': mock_agent
                })

            except Exception as e:
                print(f"Error onboarding agent: {e}")
                self.send_json_response(200, {
                    'success': False,
                    'error': f'Failed to onboard agent: {str(e)}'
                })

        except json.JSONDecodeError:
            self.send_json_response(400, {
                'success': False,
                'error': 'Invalid JSON in request body'
            })
        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_chat(self):
        """Handle chat requests"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            agent_url = data.get('agentUrl')
            message = data.get('message')
            
            if not agent_url or not message:
                self.send_json_response(400, {
                    'success': False,
                    'error': 'agentUrl and message are required'
                })
                return

            print(f"Chat request to {agent_url}: {message}")

            # Simulate A2A compliant chat response
            mock_responses = [
                "I understand your request. Let me process that for you.",
                "Based on the A2A protocol, I can help you with that task.",
                "I've received your message and will provide the requested information.",
                "As an A2A agent, I'm designed to handle various types of requests efficiently.",
                "Thank you for your query. Here's the information you requested.",
                f"Processing your request: '{message}'. Please wait while I analyze this.",
                "I'm an A2A compliant agent. Your message has been received and processed successfully."
            ]
            
            response = random.choice(mock_responses)
            
            # Simulate processing time
            time.sleep(random.uniform(1, 3))
            
            self.send_json_response(200, {
                'success': True,
                'response': response,
                'timestamp': datetime.now().isoformat(),
                'agentUrl': agent_url
            })

        except json.JSONDecodeError:
            self.send_json_response(400, {
                'success': False,
                'error': 'Invalid JSON in request body'
            })
        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_skills(self, query):
        """Handle skills requests"""
        agent_url = query.get('agentUrl', [None])[0]
        
        if not agent_url:
            self.send_json_response(400, {
                'success': False,
                'error': 'agentUrl parameter is required'
            })
            return

        print(f"Skills request for agent: {agent_url}")

        # Simulate skills response
        mock_skills = [
            'data-processing',
            'analytics', 
            'reporting',
            'integration',
            'transformation',
            'validation',
            'real-time-processing',
            'batch-processing'
        ]
        
        # Randomly select 3-6 skills
        selected_skills = random.sample(mock_skills, random.randint(3, 6))
        
        self.send_json_response(200, {
            'success': True,
            'skills': selected_skills,
            'agentUrl': agent_url
        })

    def send_json_response(self, status_code, data):
        """Send JSON response"""
        json_data = json.dumps(data, indent=2)
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(json_data.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(json_data.encode('utf-8'))

    def generate_id(self):
        """Generate a random ID"""
        import string
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))

    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def main():
    PORT = int(os.environ.get('PORT', 8081))
    
    with http.server.HTTPServer(("", PORT), A2AClientHandler) as httpd:
        print(f"A2A Client Demo Server running on http://localhost:{PORT}")
        print("Open your browser and navigate to the URL above to test the A2A client")
        print("Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

if __name__ == "__main__":
    main()
