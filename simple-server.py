#!/usr/bin/env python3
import http.server
import socketserver
import json
import urllib.parse
import os
import random
import time
from datetime import datetime
from urllib.parse import urlparse

class SimpleA2AHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="src/main/resources/web", **kwargs)

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)

        # Add CORS headers
        self.send_cors_headers()

        if path == '/api/skills':
            self.handle_skills(query)
        else:
            # Serve static files
            super().do_GET()

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        # Add CORS headers
        self.send_cors_headers()

        if path == '/api/onboard':
            self.handle_onboard()
        elif path == '/api/chat':
            self.handle_chat()
        else:
            self.send_error(404, "Not Found")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def handle_onboard(self):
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

        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_chat(self):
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

            mock_responses = [
                "I understand your request. Let me process that for you.",
                "Based on the A2A protocol, I can help you with that task.",
                "I've received your message and will provide the requested information.",
                "As an A2A agent, I'm designed to handle various types of requests efficiently.",
                "Thank you for your query. Here's the information you requested.",
                f"Processing your request: '{message}'. Analysis complete.",
                "I'm an A2A compliant agent. Your message has been received and processed successfully."
            ]
            
            response = random.choice(mock_responses)
            
            # Simulate processing time
            time.sleep(random.uniform(0.5, 2))
            
            self.send_json_response(200, {
                'success': True,
                'response': response,
                'timestamp': datetime.now().isoformat(),
                'agentUrl': agent_url
            })

        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_skills(self, query):
        agent_url = query.get('agentUrl', [None])[0]
        
        if not agent_url:
            self.send_json_response(400, {
                'success': False,
                'error': 'agentUrl parameter is required'
            })
            return

        print(f"Skills request for agent: {agent_url}")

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
        
        selected_skills = random.sample(mock_skills, random.randint(3, 6))
        
        self.send_json_response(200, {
            'success': True,
            'skills': selected_skills,
            'agentUrl': agent_url
        })

    def send_json_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        json_data = json.dumps(data, indent=2)
        self.wfile.write(json_data.encode('utf-8'))

    def generate_id(self):
        import string
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))

    def end_headers(self):
        self.send_cors_headers()
        super().end_headers()

def main():
    PORT = 8081
    
    with socketserver.TCPServer(("", PORT), SimpleA2AHandler) as httpd:
        print(f"A2A Client Server running on http://localhost:{PORT}")
        print("Open your browser and navigate to the URL above")
        print("Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

if __name__ == "__main__":
    main()
